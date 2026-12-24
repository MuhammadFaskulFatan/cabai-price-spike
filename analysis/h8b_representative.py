"""D-73: apakah pasokan Kramat Jati sejalan dengan harga eceran di provinsi lain?"""
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from analysis.h7_monthly_harvest import ROOT, design

KINDS = {"cabai_rawit": ["cabe_rawit_merah", "cabe_rawit_hijau"], "cabai_merah": ["cabe_merah_keriting", "cabe_merah_besar"]}
JAWA = {"DKI Jakarta", "Banten", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur"}


def fit(price, supply, diff=False):
    f = pd.DataFrame({"y": np.log(price), "x": np.log(supply)}).dropna()
    if diff:
        f = f.diff().dropna()
    r = sm.OLS(f.y, sm.add_constant(pd.concat([f[["x"]], design(f.index, trend=not diff)], axis=1))).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    return len(f), r.params["x"], r.pvalues["x"]


def main():
    market = pd.read_csv(ROOT / "data/raw/statistik_terkini/pasar_induk_kramat_jati.csv", parse_dates=["month_start"])
    core = pd.read_csv(ROOT / "data/final/core_province_month.csv", parse_dates=["month_start"])
    names = pd.read_csv(ROOT / "data/final/dim_province.csv").set_index("province_id").province_name
    rows = []
    for group, kinds in KINDS.items():
        supply = market[market.jenis.isin(kinds)].groupby("month_start").pasokan_ton.sum()
        prices = core[core.commodity_group == group].pivot_table(index="month_start", columns="province_id", values="price_retail").reindex(supply.index)
        for pid in prices:
            n, b, p = fit(prices[pid], supply)
            _, bd, pdiff = fit(prices[pid], supply, True)
            rows.append({"grup": group, "provinsi": names[pid], "jawa": names[pid] in JAWA, "n": n, "elastisitas": b, "p": p, "elastisitas_fd": bd, "p_fd": pdiff})
        outside = np.exp(np.log(prices[[c for c in prices if names[c] not in JAWA]]).mean(axis=1))
        print(group, "rata-rata luar Jawa: level", fit(outside, supply), "FD", fit(outside, supply, True))
    out = pd.DataFrame(rows)
    out["q"] = out.groupby("grup").p.transform(lambda p: multipletests(p, method="fdr_bh")[1])
    out["lolos"] = (out.elastisitas < 0) & (out.q < 0.05)
    print(out.groupby(["grup", "jawa"]).agg(n=("lolos", "size"), lolos=("lolos", "sum"), median=("elastisitas", "median"), fd_negatif=("elastisitas_fd", lambda s: (s < 0).sum())))
    print(out[out.grup == "cabai_rawit"].sort_values("elastisitas").round(3).to_string())
    out.round(4).to_csv(ROOT / "analysis/tables/h8b_representative.csv", index=False)


if __name__ == "__main__":
    main()
