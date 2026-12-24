"""H8: rantai pasokan cabai dari harga lama, luas panen, hasil per hektar, pasar induk, sampai harga eceran (D-71)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from analysis.h7_monthly_harvest import design, load
from analysis.spikes import episodes
from pipeline.extract.open_meteo import weather_file_name

ROOT = Path(__file__).resolve().parents[1]
RAW, TABLES = ROOT / "data" / "raw", ROOT / "analysis" / "tables"
WET_MM = 10  # hari dengan hujan >= 10 mm
SPECS = ("utama", "FE tahun", "first difference")
PIKJ = {"cabai_rawit": ["cabe_rawit_merah"], "cabai_merah": ["cabe_merah_keriting", "cabe_merah_besar"]}


def weather(group):
    """Anomali hujan (akar) dan jumlah hari hujan terhadap 1991-2020, rata-rata sentra berbobot produksi."""
    points = pd.read_csv(ROOT / "data" / "interim" / "sentra_points.csv")
    points = points[points.commodity_group == group]
    total, weights = {}, points.groupby(["anchor_latitude", "anchor_longitude"]).mean_production_ton_2019_2025.sum()
    for (lat, lon), weight in weights.items():
        daily = pd.DataFrame(json.loads((RAW / "open_meteo" / "daily" / weather_file_name(lat, lon)).read_text())["daily"])
        month = pd.PeriodIndex(daily.time, freq="M")
        rain = daily.precipitation_sum
        frame = pd.DataFrame({"rain": np.sqrt(rain.groupby(month).sum()), "wet": (rain >= WET_MM).groupby(month).sum().astype(float)})
        frame = frame[:"2026-10"]
        base = frame["1991-01":"2020-12"]
        mean, sd = base.groupby(base.index.month).mean(), base.groupby(base.index.month).std()
        z = frame.copy()
        z["rain"] = (frame.rain - mean.rain.reindex(frame.index.month).values) / sd.rain.reindex(frame.index.month).values
        z["wet"] = frame.wet - mean.wet.reindex(frame.index.month).values
        total[(lat, lon)] = z * weight / weights.sum()
    out = sum(total.values())["2017-01":]
    out.index = out.index.to_timestamp()
    return out


def fit(y, x, spec):
    frame = pd.concat([y.rename("y"), x], axis=1, sort=True).dropna()
    if spec == "first difference":
        frame = frame.diff().dropna()
    controls = design(frame.index, trend=spec == "utama", year_fe=spec == "FE tahun")
    controls = controls.loc[:, controls.std() > 0]
    return sm.OLS(frame.y, sm.add_constant(pd.concat([frame[x.columns], controls], axis=1))).fit(cov_type="HAC", cov_kwds={"maxlags": 6}), len(frame)


def bh(p):
    p = np.asarray(p); order = np.argsort(p); n = len(p)
    q = np.minimum.accumulate((p[order] * n / np.arange(1, n + 1))[::-1])[::-1]
    out = np.empty(n); out[order] = np.minimum(q, 1); return out


def main():
    holiday = pd.read_csv(ROOT / "data" / "final" / "dim_month.csv", parse_dates=["month_start"]).set_index("month_start")
    market = pd.read_csv(RAW / "statistik_terkini" / "pasar_induk_kramat_jati.csv", parse_dates=["month_start"])
    area_all = pd.read_csv(RAW / "statistik_hortikultura" / "luas_panen_bulanan_nasional.csv", parse_dates=["month_start"])
    rows, spikes = [], []
    for group in ("cabai_merah", "cabai_rawit"):
        flags, harvest = load(group)
        area = area_all[area_all.commodity_group == group].set_index("month_start").harvested_area_ha
        yield_ = harvest / area
        price = np.log(flags.price)
        rain = weather(group)
        lag36 = lambda s: sum(s.shift(k) for k in range(3, 7)) / 4
        part = market[market.jenis.isin(PIKJ[group])]
        supply = part.groupby("month_start").pasokan_ton.sum()
        mprice = (part.harga_idr_per_kg * part.pasokan_ton).groupby(part.month_start).sum() / supply
        lebaran = (holiday.months_to_idulfitri == -1).astype(float).rename("pra_lebaran")
        december = pd.Series((flags.index.month == 12).astype(float), index=flags.index, name="desember")
        la, ly = np.log(area), np.log(yield_)
        tests = {
            "T1 harga 3-6 bulan lalu -> luas panen": (la, pd.DataFrame({"harga": lag36(price)})),
            "T1b + hujan 3-6 bulan lalu": (la, pd.DataFrame({"harga": lag36(price), "hujan": lag36(rain.rain)})),
            "T1c + luas panen 3-6 bulan lalu": (la, pd.DataFrame({"harga": lag36(price), "luas_lama": lag36(la)})),
            "T2 hujan -> hasil per ha": (ly, pd.DataFrame({"hujan": (rain.rain + rain.rain.shift(1)) / 2})),
            "T2b hari hujan -> hasil per ha": (ly, pd.DataFrame({"hari_hujan": (rain.wet + rain.wet.shift(1)) / 2})),
            "T3 luas & hasil/ha -> harga eceran": (price, pd.DataFrame({"luas": la, "hasil_per_ha": ly})),
            "T4 pasokan -> harga Kramat Jati": (np.log(mprice), pd.DataFrame({"pasokan": np.log(supply)})),
            "T4b pasokan KJ -> harga eceran nasional": (price, pd.DataFrame({"pasokan": np.log(supply)})),
            "T5 hari hujan -> pasokan Kramat Jati": (np.log(supply), pd.DataFrame({"hari_hujan": rain.wet})),
            "T5b panen nasional -> pasokan Kramat Jati": (np.log(supply), pd.DataFrame({"panen": np.log(harvest)})),
            "T6 pra-Lebaran -> harga, panen dikontrol": (price, pd.concat([lebaran, pd.DataFrame({"luas": la, "hasil_per_ha": ly})], axis=1)),
            "T7 hari hujan -> harga eceran": (price, pd.DataFrame({"hari_hujan": rain.wet})),
        }
        for name, (y, x) in tests.items():
            fits = {s: fit(y, x, s) for s in SPECS}
            for v in x.columns:
                rows.append({"grup": group, "uji": name, "variabel": v, "n": fits["utama"][1], "b": fits["utama"][0].params[v], "p": fits["utama"][0].pvalues[v],
                             **{f"b_{s}": fits[s][0].params[v] for s in SPECS[1:]}, **{f"p_{s}": fits[s][0].pvalues[v] for s in SPECS[1:]}, "r2": fits["utama"][0].rsquared})
        anomaly = lambda s: 100 * (np.exp(sm.OLS(s, sm.add_constant(design(s.index))).fit().resid) - 1)
        a, y_, sup = anomaly(la), anomaly(ly), anomaly(np.log(supply))
        for _, e in episodes(flags).iterrows():
            w = slice(e.start, e.end); pre = pd.date_range(end=e.start - pd.DateOffset(months=3), periods=4, freq="MS")
            m = lambda s: s.loc[w].mean() if len(s.loc[w]) else np.nan
            spikes.append({"grup": group, "mulai": e.start.strftime("%Y-%m"), "selesai": e.end.strftime("%Y-%m"), "puncak": e.peak_ratio, "luas_pct": m(a), "hasil_ha_pct": m(y_),
                           "pasokan_KJ_pct": m(sup), "hari_hujan_ekstra": m(rain.wet), "hujan_z": m(rain.rain), "rasio_harga_3_6_bln_sebelum": flags.ratio.reindex(pre).mean()})
    out = pd.DataFrame(rows); out["q"] = bh(out.p)
    out["tanda_tetap"] = (np.sign(out.b) == np.sign(out["b_FE tahun"])) & (np.sign(out.b) == np.sign(out["b_first difference"]))
    out.to_csv(TABLES / "h8_tests.csv", index=False); spikes = pd.DataFrame(spikes); spikes.to_csv(TABLES / "h8_spikes.csv", index=False)
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
    print(out.round(3).to_string()); print(spikes.round(2).to_string())


if __name__ == "__main__":
    main()
