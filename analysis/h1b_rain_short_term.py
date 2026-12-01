"""H1b: uji tambahan setelah publikasi case study (D-67).

Empat bagian, aturan ditulis di D-67 sebelum script ini dijalankan:

(A) Hujan jangka pendek. Panel provinsi bertitik sentra x bulan, sama dengan H1 kecuali lag dan outcome:
        log(harga) = sum_k [b_k * anomali_{t-k} + c_k * anomali_{t-k}^2], k = 0, 1
                     + FE provinsi + FE month-of-year + trend + ONI + e
    Outcome utama: harga pedagang besar dan harga eceran (tier main). Harga produsen sebagai pembanding.
    "Hujan berlebih menaikkan harga dalam waktu dekat" didukung kalau efek kumulatif lag 0-1 di anomali +1,5
    positif dengan p < 0,05 dan tandanya tetap positif di (a) winsorize, (c) tanpa bulan imputasi, (d) FE tahun-bulan,
    dan dummy basah. Dibantah kalau efek di +1,5 negatif dengan p < 0,05. Selain itu tidak terbukti. Sama untuk -1,5.

(B) Hujan sebelum tiap lonjakan nasional (deskriptif). Indeks nasional = rata-rata rain_anomaly provinsi bertitik sentra,
    berbobot produksi tahunan (2026 memakai bobot 2025). Rata-rata indeks 4 bulan sebelum bulan pertama lonjakan:
    lebih kering < -0,25, lebih basah > +0,25, selain itu sekitar normal.

(C) Angka surplus dari tabel prognosa Bapanas di Buletin Konsumsi Pangan Nomor 1 2022-2026 (deskriptif).

(D) Lama lonjakan nasional dan provinsi (deskriptif).

    python -m analysis.h1b_rain_short_term
"""
import json
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm

from analysis.h1_weather import DK_LAGS, combination, joint_test, prepare
from analysis.style import FIGURES, GROUP_COLOR, GROUP_LABEL, INK_2, MUTED, ROOT, SURFACE, TABLES, load_core, md, plt, setup

ALPHA = 0.05
SHORT_LAGS = (0, 1)
POINTS = (-1.5, 1.5)
CATEGORY_CUT = 0.25
PRE_MONTHS = 4
PERMUTATIONS = 10_000
SEED = 2026

OUTCOMES = {
    "pedagang besar": ("log_wholesale", "price_wholesale_tier", "price_wholesale_is_imputed"),
    "eceran": ("log_retail", "price_retail_tier", "price_retail_is_imputed"),
    "produsen (pembanding)": ("log_producer", "price_producer_tier", "price_producer_is_imputed"),
}


# ---------------------------------------------------------------- (A) panel hujan jangka pendek

def sample_for(data, group, outcome, tier_column, mask=None):
    sample = data[(data["commodity_group"] == group) & (data[tier_column] == "main")]
    if outcome == "log_producer":
        sample = sample[sample["in_producer_price_analysis"]]
    if mask is not None:
        sample = sample[mask.loc[sample.index]]
    return sample


def fit_terms(sample, outcome, terms, fe="moy", controls=("trend", "oni_anomaly")):
    sample = sample.dropna(subset=[outcome, *terms, *controls]).copy()
    blocks = [sample[list(terms) + list(controls)], pd.get_dummies(sample["province_id"], prefix="p", drop_first=True, dtype=float)]
    if fe == "moy":
        blocks.append(pd.get_dummies(sample["moy"], prefix="m", drop_first=True, dtype=float))
    else:
        blocks.append(pd.get_dummies(sample["month"].astype(str), prefix="ym", drop_first=True, dtype=float))
    X = sm.add_constant(pd.concat(blocks, axis=1))
    fitted = sm.OLS(sample[outcome], X).fit(cov_type="hac-groupsum", cov_kwds={"time": sample["time"].to_numpy(), "maxlags": DK_LAGS})
    return fitted, sample


def quadratic_terms(sample, variable, lags):
    terms = []
    for k in lags:
        name = f"{variable}_l{k}"
        sample[f"{name}_sq"] = sample[name] ** 2
        terms += [name, f"{name}_sq"]
    return terms


def quadratic_row(fitted, variable, lags):
    row = {}
    row["semua_lag_chi2"], row["semua_lag_p"] = joint_test(fitted, [t for k in lags for t in (f"{variable}_l{k}", f"{variable}_l{k}_sq")])
    for value in POINTS:
        weights = {f"{variable}_l{k}": value for k in lags}
        weights.update({f"{variable}_l{k}_sq": value ** 2 for k in lags})
        effect, low, high, p = combination(fitted, weights)
        key = f"{value:+.1f}"
        row[f"efek_{key}_pct"], row[f"ci_bawah_{key}"], row[f"ci_atas_{key}"], row[f"p_{key}"] = effect, low, high, p
    return row


def run_quadratic(data, group, label, outcome_key, variable="rain_anomaly", lags=SHORT_LAGS, fe="moy", controls=("trend", "oni_anomaly"), mask=None):
    outcome, tier_column, _ = OUTCOMES[outcome_key]
    sample = sample_for(data, group, outcome, tier_column, mask).copy()
    terms = quadratic_terms(sample, variable, lags)
    fitted, used = fit_terms(sample, outcome, terms, fe, controls)
    return {"grup": group, "harga": outcome_key, "spesifikasi": label, "n": len(used), "provinsi": used["province_id"].nunique(),
            **quadratic_row(fitted, variable, lags)}


def run_dummies(data, group, outcome_key, kind):
    """kind = 'kategori' (dummy kering < -1 dan basah > +1) atau 'ekstrem' (rain_is_extreme dari audit)."""
    outcome, tier_column, _ = OUTCOMES[outcome_key]
    sample = sample_for(data, group, outcome, tier_column).copy()
    if kind == "kategori":
        names = {"kering": [f"rain_dry_l{k}" for k in SHORT_LAGS], "basah": [f"rain_wet_l{k}" for k in SHORT_LAGS]}
    else:
        for k in SHORT_LAGS:
            sample[f"rain_is_extreme_l{k}"] = sample[f"rain_is_extreme_l{k}"].astype(float)
        names = {"bulan ekstrem": [f"rain_is_extreme_l{k}" for k in SHORT_LAGS]}
    terms = [t for group_terms in names.values() for t in group_terms]
    fitted, used = fit_terms(sample, outcome, terms)
    rows = []
    for category, category_terms in names.items():
        effect, low, high, p = combination(fitted, {t: 1.0 for t in category_terms})
        share = used[category_terms[0]].mean() * 100
        rows.append({"grup": group, "harga": outcome_key, "kategori": category, "porsi_bulan_pct": share, "efek_lag0_1_pct": effect,
                     "ci_bawah": low, "ci_atas": high, "p": p, "n": len(used)})
    return rows


def panel(data):
    rows, dummy_rows = [], []
    for group in GROUP_LABEL:
        for outcome_key, (_, _, imputed) in OUTCOMES.items():
            not_imputed = data[imputed] != True  # noqa: E712
            specs = [
                ("utama", {}),
                ("(a) winsorize 1/99", {"variable": "rain_anomaly_wins"}),
                ("(c) tanpa bulan imputasi", {"mask": not_imputed}),
                ("(d) FE tahun-bulan", {"fe": "ym", "controls": ()}),
                ("lag 0-4", {"lags": (0, 1, 2, 3, 4)}),
            ]
            for label, kwargs in specs:
                rows.append(run_quadratic(data, group, label, outcome_key, **kwargs))
            dummy_rows += run_dummies(data, group, outcome_key, "kategori")
            dummy_rows += run_dummies(data, group, outcome_key, "ekstrem")
    return pd.DataFrame(rows), pd.DataFrame(dummy_rows)


def decide(results, dummies):
    """Keputusan D-67 per komoditas x harga, untuk sisi basah (+1,5) dan kering (-1,5)."""
    rows = []
    for (group, outcome_key), part in results.groupby(["grup", "harga"], sort=False):
        part = part.set_index("spesifikasi")
        for side, key, category in (("basah", "+1.5", "basah"), ("kering", "-1.5", "kering")):
            main_effect, main_p = part.loc["utama", f"efek_{key}_pct"], part.loc["utama", f"p_{key}"]
            checks = [part.loc[s, f"efek_{key}_pct"] for s in ("(a) winsorize 1/99", "(c) tanpa bulan imputasi", "(d) FE tahun-bulan")]
            dummy = dummies[(dummies["grup"] == group) & (dummies["harga"] == outcome_key) & (dummies["kategori"] == category)]["efek_lag0_1_pct"].iloc[0]
            checks.append(dummy)
            if main_effect > 0 and main_p < ALPHA and all(c > 0 for c in checks):
                verdict = "didukung"
            elif main_effect < 0 and main_p < ALPHA:
                verdict = "dibantah"
            else:
                verdict = "tidak terbukti"
            rows.append({"grup": group, "harga": outcome_key, "sisi": side, "efek_utama_pct": main_effect, "p_utama": main_p,
                         "tanda_sama_di_semua_cek": all(np.sign(c) == np.sign(main_effect) for c in checks), "keputusan": verdict})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- (B) hujan sebelum tiap lonjakan nasional

def national_index():
    core = load_core()
    core = core[core["weather_status"] == "observed"].copy()
    core["year"] = core["month"].dt.year
    weights_2025 = core[core["year"] == 2025].groupby(["commodity_group", "province_id"])["production_annual_ton"].first()
    missing = core["production_annual_ton"].isna()
    core["bobot_2025"] = missing
    core.loc[missing, "production_annual_ton"] = [weights_2025.get((g, p), np.nan) for g, p in zip(core.loc[missing, "commodity_group"], core.loc[missing, "province_id"])]
    core = core.dropna(subset=["rain_anomaly", "production_annual_ton"])
    index = core.groupby(["commodity_group", "month"]).apply(
        lambda g: pd.Series({"indeks": np.average(g["rain_anomaly"], weights=g["production_annual_ton"]),
                             "provinsi": g["province_id"].nunique(), "bobot_2025": bool(g["bobot_2025"].any())}), include_groups=False)
    return index.reset_index()


def label(value):
    if value < -CATEGORY_CUT:
        return "lebih kering"
    if value > CATEGORY_CUT:
        return "lebih basah"
    return "sekitar normal"


def before_spikes(index):
    episodes = pd.read_csv(TABLES / "spike_episodes_national.csv")
    rows, tests = [], []
    rng = np.random.default_rng(SEED)
    for group in GROUP_LABEL:
        series = index[index["commodity_group"] == group].set_index("month")["indeks"].sort_index()
        prior = series.rolling(PRE_MONTHS).mean().shift(1)  # rata-rata t-4 .. t-1
        part = episodes[episodes["commodity_group"] == group]
        onsets = []
        for _, episode in part.iterrows():
            start = pd.Period(episode["start"], "M")
            end = pd.Period(episode["end"], "M")
            window = series.loc[start - PRE_MONTHS:start - 1]
            during = series.loc[start:end]
            onsets.append(start)
            rows.append({"grup": group, "mulai": str(start), "selesai": str(end), "bulan": int(episode["months"]),
                         "puncak_rasio": episode["peak_ratio"], "puncak_harga": episode["peak_price"],
                         "hujan_4_bulan_sebelum": window.mean(), "hujan_per_bulan_sebelum": ", ".join(f"{v:+.2f}" for v in window.to_numpy()),
                         "hujan_saat_lonjakan": during.mean(), "kategori": label(window.mean())})
        # pembanding: semua bulan model selain bulan awal lonjakan, uji permutasi bulan awal
        eligible = prior[(prior.index >= pd.Period("2019-01", "M")) & (prior.index <= pd.Period("2026-10", "M"))].dropna()
        onset_values = eligible[eligible.index.isin(onsets)]
        others = eligible[~eligible.index.isin(onsets)]
        observed = onset_values.mean() - others.mean()
        draws = []
        values = eligible.to_numpy()
        for _ in range(PERMUTATIONS):
            pick = rng.choice(len(values), size=len(onset_values), replace=False)
            mask = np.zeros(len(values), bool)
            mask[pick] = True
            draws.append(values[mask].mean() - values[~mask].mean())
        draws = np.array(draws)
        tests.append({"grup": group, "jumlah_lonjakan": len(onset_values), "rata_hujan_sebelum_lonjakan": onset_values.mean(),
                      "rata_hujan_bulan_lain": others.mean(), "selisih": observed,
                      "p_permutasi_dua_sisi": float((np.abs(draws) >= abs(observed)).mean())})
    return pd.DataFrame(rows), pd.DataFrame(tests)


# ---------------------------------------------------------------- (C) angka surplus Bapanas

MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def merge_tokens(line):
    """Teks PDF kadang memecah angka: "1 .385.035", "5 0.751", "1 0,889". Tidak ada nilai tabel yang hanya satu digit,
    jadi token satu digit selalu potongan dari angka berikutnya, dan token yang diawali titik/koma milik angka sebelumnya."""
    merged = []
    pending = ""
    for token in line.split():
        if token[0] in ".," and merged and not pending:
            merged[-1] += token
            continue
        token = pending + token
        pending = ""
        if len(token) == 1 and token.isdigit():
            pending = token
            continue
        merged.append(token)
    return [float(t.replace(".", "").replace(",", "")) for t in merged]


# posisi kolom produksi dan kebutuhan total per edisi (urutan kolom berbeda antar tahun)
COLUMN_MAP = {2022: (0, 6), 2023: (0, 4), 2024: (2, 7), 2025: (2, 7), 2026: (2, 7)}


def prognosa_tables():
    """Baca tabel prognosa bulanan dari teks PDF yang sudah diekstrak di Fase 2 (data/raw/buletin/tables).
    2022: produksi, ketersediaan, kehilangan, konsumsi langsung, horeka, industri, kebutuhan total, neraca, stok akhir.
    2023: produksi, konsumsi langsung, horeka, industri, kebutuhan total, neraca, stok N-1, penyusutan, neraca kumulatif.
    2024-2026: stok awal, susut, produksi, ketersediaan, rumah tangga, horeka, industri, kebutuhan total, neraca."""
    rows = []
    for path in sorted((ROOT / "data" / "raw" / "buletin" / "tables").glob("*.json")):
        if path.name.endswith(".meta.json"):
            continue
        edition = json.loads(path.read_text(encoding="utf-8"))
        for page in edition["pages"]:
            text = page["text"]
            for match in re.finditer(r"Tabel 7\.\d+\.? Prognosa Cabai (Besar|Rawit) Bulan[^\n]*Tahun (\d{4})", text):
                group = "cabai_merah" if match.group(1) == "Besar" else "cabai_rawit"
                year = int(re.search(r"tahun_(\d{4})", path.name).group(1))
                production_col, need_col = COLUMN_MAP[year]
                for line in text[match.end():].split("\n"):
                    name = line.split(" ")[0]
                    name = {"Sepetember": "September", "Sepetembe": "September", "Desembr": "Desember"}.get(name, name)
                    if name == "Total":
                        break
                    if name not in MONTHS:
                        continue
                    values = merge_tokens(line[len(line.split(" ")[0]):])
                    rows.append({"tahun": year, "grup": group, "bulan": name, "kolom": len(values),
                                 "produksi_ton": values[production_col], "kebutuhan_ton": values[need_col], "halaman": page["page"], "file": path.name})
    frame = pd.DataFrame(rows).drop_duplicates(["tahun", "grup", "bulan"])
    assert (frame["kolom"] == 9).all(), frame[frame["kolom"] != 9]
    return frame


def surplus_summary(monthly):
    rows = []
    for (year, group), part in monthly.groupby(["tahun", "grup"]):
        production, need = part["produksi_ton"].sum(), part["kebutuhan_ton"].sum()
        surplus_months = int((part["produksi_ton"] > part["kebutuhan_ton"]).sum())
        rows.append({"tahun": year, "grup": group, "produksi_ton": production, "kebutuhan_ton": need, "produksi_dibanding_kebutuhan": production / need,
                     "bulan_produksi_melebihi_kebutuhan": surplus_months, "bulan_terbaca": len(part),
                     "selisih_bulanan_terkecil_ton": (part["produksi_ton"] - part["kebutuhan_ton"]).min()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- (D) lama lonjakan

def durations():
    national = pd.read_csv(TABLES / "spike_episodes_national.csv")
    province = pd.read_csv(TABLES / "spike_episodes_province.csv")
    province = province[province["start"] >= "2019-01"]
    rows = []
    for level, frame in (("nasional", national), ("provinsi", province)):
        for group in GROUP_LABEL:
            months = frame[frame["commodity_group"] == group]["months"]
            rows.append({"tingkat": level, "grup": group, "episode": len(months), "median_bulan": months.median(), "rata_bulan": months.mean(),
                         "maks_bulan": months.max(), "porsi_1_2_bulan_pct": (months <= 2).mean() * 100, "porsi_lebih_3_bulan_pct": (months > 3).mean() * 100})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- chart

def chart_before_spikes(spikes, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharex=True)
    for ax, group in zip(axes, GROUP_LABEL):
        part = spikes[spikes["grup"] == group].reset_index(drop=True)
        y = np.arange(len(part))[::-1]
        ax.axvspan(-CATEGORY_CUT, CATEGORY_CUT, color="#eceae6", zorder=0)
        ax.axvline(0, color=MUTED, lw=0.8)
        ax.scatter(part["hujan_4_bulan_sebelum"], y, s=part["puncak_rasio"] * 60, color=GROUP_COLOR[group], zorder=3)
        ax.set_yticks(y, [f"{m}  ({r:.2f}x)" for m, r in zip(part["mulai"], part["puncak_rasio"])])
        ax.set_title(GROUP_LABEL[group], loc="left")
        ax.grid(axis="y", visible=False)
    fig.supxlabel("Anomali hujan rata-rata 4 bulan sebelum lonjakan (kiri lebih kering, kanan lebih basah)", fontsize=8, color=INK_2, y=0.07)
    fig.suptitle("Hujan di daerah sentra sebelum tiap lonjakan harga nasional", x=0.01, ha="left", fontsize=11)
    fig.text(0.01, 0.01, "Indeks berbobot produksi; area abu-abu = sekitar normal (±0,25). Ukuran titik = puncak harga terhadap median 12 bulan.", fontsize=7.5, color=INK_2)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(path, dpi=160, facecolor=SURFACE)
    plt.close(fig)


def main():
    setup()
    data, _ = prepare()
    data["log_retail"] = np.log(data["price_retail"])

    results, dummies = panel(data)
    verdict = decide(results, dummies)
    index = national_index()
    spikes, permutation = before_spikes(index)
    monthly = prognosa_tables()
    surplus = surplus_summary(monthly)
    duration = durations()

    results.to_csv(TABLES / "h1b_short_term_results.csv", index=False)
    dummies.to_csv(TABLES / "h1b_short_term_dummies.csv", index=False)
    verdict.to_csv(TABLES / "h1b_verdict.csv", index=False)
    index.assign(month=index["month"].astype(str)).to_csv(TABLES / "h1b_national_rain_index.csv", index=False)
    spikes.to_csv(TABLES / "h1b_rain_before_spikes.csv", index=False)
    permutation.to_csv(TABLES / "h1b_rain_before_spikes_test.csv", index=False)
    monthly.to_csv(TABLES / "h1b_prognosa_monthly.csv", index=False)
    surplus.to_csv(TABLES / "h1b_surplus.csv", index=False)
    duration.to_csv(TABLES / "h1b_spike_duration.csv", index=False)
    chart_before_spikes(spikes, FIGURES / "h1b_rain_before_spikes.png")

    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 30)
    cols = ["grup", "harga", "spesifikasi", "n", "semua_lag_p", "efek_-1.5_pct", "p_-1.5", "efek_+1.5_pct", "p_+1.5"]
    print(results[cols].round(3).to_string(index=False))
    print(dummies.round(3).to_string(index=False))
    print(verdict.round(3).to_string(index=False))
    print(spikes.drop(columns=["hujan_per_bulan_sebelum"]).round(2).to_string(index=False))
    print(permutation.round(3).to_string(index=False))
    print(surplus.round(2).to_string(index=False))
    print(duration.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
