"""H7: apakah panen nasional turun di bulan harga cabai melonjak? Aturan: D-69.

Data panen: Statistik Hortikultura BPS 2020-2025, produksi nasional per bulan.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from analysis.spikes import episodes, flag_spikes

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "analysis" / "tables"
HARVEST = ROOT / "data" / "raw" / "statistik_hortikultura" / "produksi_bulanan_nasional.csv"
# Kebutuhan setahun (ton) dari tabel penyediaan/prognosa di Buletin Konsumsi Pangan; hanya cabai rawit punya 2020-2021
SURPLUS = ROOT / "analysis" / "tables" / "h1b_surplus.csv"
NEED_2020_2021 = {2020: 901538, 2021: 950781}


def load(group):
    prices = pd.read_csv(ROOT / "data" / "final" / "price_monthly_national.csv", parse_dates=["month_start"])
    prices = prices[(prices.price_type == "eceran") & (prices.commodity == group) & (prices.month_start <= "2026-10-01")]
    flags = flag_spikes(prices.set_index("month_start").price_idr_per_kg.sort_index())
    harvest = pd.read_csv(HARVEST, parse_dates=["month_start"])
    harvest = harvest[harvest.commodity_group == group].set_index("month_start").production_ton
    return flags, harvest


def design(index, trend=True, year_fe=False):
    parts = [pd.get_dummies(index.month, prefix="m", drop_first=True, dtype=float).set_axis(index)]
    if year_fe:
        parts.append(pd.get_dummies(index.year, prefix="y", drop_first=True, dtype=float).set_axis(index))
    elif trend:
        parts.append(pd.Series(np.arange(len(index), dtype=float), index=index, name="trend"))
    return pd.concat(parts, axis=1)


def regress(flags, harvest, spec):
    frame = pd.DataFrame({"y": np.log(flags.price), "x0": np.log(harvest)}).dropna()
    if spec == "first difference":
        frame = frame.diff()
    frame["x1"] = frame.x0.shift(1)
    frame = frame.dropna()
    controls = design(frame.index, trend=spec in ("utama",), year_fe=spec == "FE tahun")
    fit = sm.OLS(frame.y, sm.add_constant(pd.concat([frame[["x0", "x1"]], controls], axis=1))).fit(
        cov_type="HAC", cov_kwds={"maxlags": 6})
    test = fit.t_test("x0 + x1 = 0")
    return {"spesifikasi": spec, "n": len(frame), "lag0": fit.params["x0"], "p_lag0": fit.pvalues["x0"],
            "kumulatif": float(test.effect[0]), "p_kumulatif": float(test.pvalue)}


def main():
    regressions, spikes, monthly = [], [], []
    surplus = pd.read_csv(SURPLUS)
    for group in ("cabai_merah", "cabai_rawit"):
        flags, harvest = load(group)
        for spec in ("utama", "tanpa trend", "FE tahun", "first difference"):
            regressions.append({"grup": group, **regress(flags, harvest, spec)})
        fit = sm.OLS(np.log(harvest), sm.add_constant(design(harvest.index))).fit()
        gap = 100 * (np.exp(fit.resid) - 1)
        trailing = 100 * (harvest / harvest.shift(1).rolling(12).mean() - 1)
        need = surplus[surplus.grup == group].set_index("tahun").kebutuhan_ton.to_dict()
        if group == "cabai_rawit":
            need = {**NEED_2020_2021, **need}
        table = pd.DataFrame({"panen_ton": harvest, "selisih_normal_pct": gap, "selisih_12_bulan_pct": trailing,
                              "harga": flags.price.reindex(harvest.index), "rasio_harga": flags.ratio.reindex(harvest.index),
                              "melonjak": flags.is_spike.reindex(harvest.index).astype(bool)})
        table["panen_per_kebutuhan"] = harvest / pd.Series([need.get(d.year, np.nan) / 12 for d in harvest.index], index=harvest.index)
        monthly.append(table.reset_index().assign(grup=group))
        for _, e in episodes(flags).iterrows():
            part = table.loc[e.start:e.end]
            if len(part) != e.months:
                continue
            mean = part.selisih_normal_pct.mean()
            spikes.append({"grup": group, "mulai": e.start.strftime("%Y-%m"), "selesai": e.end.strftime("%Y-%m"), "bulan": e.months,
                           "puncak_rasio": e.peak_ratio, "selisih_normal_pct": mean, "selisih_12_bulan_pct": part.selisih_12_bulan_pct.mean(),
                           "panen_per_kebutuhan_terendah": part.panen_per_kebutuhan.min(),
                           "kategori": "turun" if mean < -5 else "naik" if mean > 5 else "sekitar normal"})
    regressions, spikes, monthly = pd.DataFrame(regressions), pd.DataFrame(spikes), pd.concat(monthly)
    regressions.to_csv(TABLES / "h7_regressions.csv", index=False)
    spikes.to_csv(TABLES / "h7_spikes.csv", index=False)
    monthly.to_csv(TABLES / "h7_monthly.csv", index=False)
    print(regressions.round(3).to_string()); print(spikes.round(2).to_string())
    print(monthly.groupby(["grup", "melonjak"])[["selisih_normal_pct", "selisih_12_bulan_pct", "panen_per_kebutuhan"]].agg(["mean", "min", "count"]).round(2).to_string())


if __name__ == "__main__":
    main()
