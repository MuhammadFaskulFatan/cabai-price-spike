"""Tiga chart untuk halaman harga cabai di website, versi Indonesia dan Inggris.

Jalankan: python -m analysis.website_charts <folder tujuan>
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from analysis.h7_monthly_harvest import ROOT, load  # noqa: E402
from analysis.spikes import episodes  # noqa: E402

ORANGE, SHADE, INK, MID, GREY, LIGHT, GRID = "#C8501E", "#F6DDD0", "#1B2A41", "#5F5E58", "#8A8880", "#E9E7E1", "#E6E4DE"
plt.rcParams.update({"font.family": "Liberation Sans", "text.color": INK, "axes.edgecolor": GRID, "xtick.color": MID, "ytick.color": MID,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
MONTHS = {"id": ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"],
          "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]}
PX = 100
LANG = "id"


def tr(indonesian, english):
    return english if LANG == "en" else indonesian


def canvas(height, title, subtitle, source):
    fig = plt.figure(figsize=(1080 / PX, height / PX), dpi=PX, facecolor="white")
    fig.text(0.06, 1 - 55 / height, title, fontsize=31, fontweight="bold", va="top", linespacing=1.15)
    lines = title.count("\n") + 1
    fig.text(0.06, 1 - (72 + 51 * lines) / height, subtitle, fontsize=19.5, color=MID, va="top", linespacing=1.25)
    fig.text(0.06, 34 / height, source, fontsize=15.5, color=MID, va="bottom", linespacing=1.3)
    return fig


def style(ax, ticks, labels):
    ax.set_yticks(ticks, labels, fontsize=17)
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=8)


def shade(ax, eps):
    for e in eps.itertuples():
        ax.axvspan(e.start - pd.Timedelta(days=15), e.end + pd.Timedelta(days=15), color=SHADE, lw=0, zorder=0)


def chart_price(flags, out):
    p = flags.price; eps = episodes(flags)
    fig = canvas(1080, tr("Sejak 2019, harga cabai rawit\nsudah sepuluh kali melonjak", "Bird's eye chili prices have\nspiked ten times since 2019"),
                 tr("Harga rata-rata cabai rawit per kilo di pasar tradisional seluruh Indonesia.\nArea berwarna menandai bulan saat harga melonjak.",
                    "Average price per kilo in traditional markets across Indonesia.\nShaded areas mark the months when prices spiked."),
                 tr("Dihitung dari data harga Bank Indonesia (PIHPS), Januari 2018 sampai Oktober 2026.", "Calculated from Bank Indonesia price data (PIHPS), January 2018 to October 2026."))
    ax = fig.add_axes([0.185, 0.135, 0.765, 0.56])
    shade(ax, eps); ax.plot(p.index, p, color=ORANGE, lw=3.2, solid_capstyle="round")
    style(ax, [0, 20000, 40000, 60000, 80000, 100000], ["Rp 0"] + [tr(f"Rp {k} ribu", f"Rp {k},000") for k in (20, 40, 60, 80, 100)])
    ax.set_ylim(0, 104000); ax.set_xlim(pd.Timestamp("2017-12-01"), pd.Timestamp("2027-01-15"))
    ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in range(2018, 2027)], range(2018, 2027), fontsize=17)
    ax.scatter([p.index[-1]], [p.iloc[-1]], s=90, color=ORANGE, zorder=5, edgecolor="white", lw=2)
    ax.annotate(tr("Oktober 2026:\nRp 92 ribu", "October 2026:\nRp 92,400"), (p.index[-1], p.iloc[-1]), xytext=(-24, -2), textcoords="offset points", ha="right", va="center", fontsize=18, fontweight="bold")
    fig.savefig(out / tr("cabai-harga-rawit.png", "chili-prices.png")); plt.close(fig)


def chart_supply(flags, supply, out):
    p = flags.price.reindex(supply.index); eps = episodes(flags.loc[supply.index[0]:supply.index[-1]])
    fig = canvas(1350, tr("Setiap kali harga cabai rawit melonjak,\npasokan ke Kramat Jati sedang turun", "Each time chili prices spiked,\nless chili was arriving at Kramat Jati"),
                 tr("Cabai rawit, Januari 2023 sampai Agustus 2026. Garis putus-putus menandai\nbulan pertama saat harga melonjak.",
                    "Bird's eye chili, January 2023 to August 2026. Dashed lines mark the first\nmonth of each price spike."),
                 tr("Dihitung dari data harga Bank Indonesia (PIHPS) dan data pasokan Pasar Induk\nKramat Jati, Jakarta, yang diterbitkan Kementerian Pertanian.",
                    "Calculated from Bank Indonesia price data (PIHPS) and supply data for the Kramat Jati\nwholesale market in Jakarta, published by the Ministry of Agriculture."))
    top = fig.add_axes([0.185, 0.485, 0.765, 0.245]); bot = fig.add_axes([0.185, 0.135, 0.765, 0.245])
    for ax, s, color, name in ((top, p, GREY, tr("Harga rata-rata di pasar seluruh Indonesia, per kilo", "Average retail price across Indonesia, per kilo")), (bot, supply, ORANGE, tr("Pasokan ke Pasar Induk Kramat Jati, ton per bulan", "Supply to the Kramat Jati wholesale market, tons per month"))):
        for e in eps.itertuples():
            ax.axvline(e.start, color=INK, lw=1.5, ls=(0, (4, 4)), alpha=0.65, zorder=1)
        ax.plot(s.index, s, color=color, lw=3.4, solid_capstyle="round", zorder=3)
        ax.scatter(eps.start, s.loc[eps.start], s=110, color=color, edgecolor="white", lw=2, zorder=4)
        ax.set_title(name, loc="left", x=-0.163, fontsize=19.5, fontweight="bold", color=INK, pad=40)
        ax.set_xlim(pd.Timestamp("2022-12-10"), pd.Timestamp("2026-09-10"))
        ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in range(2023, 2027)], range(2023, 2027), fontsize=17)
    style(top, [0, 40000, 80000], ["Rp 0", tr("Rp 40 ribu", "Rp 40,000"), tr("Rp 80 ribu", "Rp 80,000")]); top.set_ylim(0, 90000)
    style(bot, [0, 1000, 2000], ["0", tr("1.000", "1,000"), tr("2.000", "2,000")]); bot.set_ylim(0, 2150)
    for i, e in enumerate(eps.itertuples()):
        ha = ("center", "center", "right", "left")[i]; at = e.start + pd.Timedelta(days=(0, 0, 25, -5)[i])
        top.text(at, 92500, f"{MONTHS[LANG][e.start.month - 1]} {e.start.year}", ha=ha, va="bottom", fontsize=15.5, color=INK)
        prev = supply.shift(1).rolling(3).mean()[e.start]
        bot.text(at, 2200, tr("turun {}%", "down {}%").format(round(100 * (1 - supply[e.start] / prev))), ha=ha, va="bottom", fontsize=16.5, fontweight="bold", color=INK)
    fig.text(0.06, 0.073, tr("Persentase penurunan dibanding rata-rata pasokan tiga bulan sebelumnya.", "Percentages compare with the average supply of the previous three months."), fontsize=15.5, color=MID, va="bottom")
    fig.savefig(out / tr("cabai-pasokan.png", "chili-supply.png")); plt.close(fig)


def chart_provinces(out):
    d = pd.read_csv(ROOT / "analysis/tables/h8b_representative.csv"); d = d[d.grup == "cabai_rawit"].set_index("provinsi")
    prov = pd.read_csv(ROOT / "data/final/dim_province.csv")
    prov["g"] = prov.island_group.replace({"Bali dan Nusa Tenggara": "Bali, Nusa Tenggara", "Maluku": "Maluku, Papua", "Papua": "Maluku, Papua"})
    short = {"Kepulauan Bangka Belitung": "Bangka Belitung", "Kepulauan Riau": "Kep. Riau", "Nusa Tenggara Barat": "NTB", "Nusa Tenggara Timur": "NTT", "DI Yogyakarta": "Yogyakarta", "DKI Jakarta": "Jakarta"}
    if LANG == "en":
        short.update({"Kepulauan Riau": "Riau Islands", "Nusa Tenggara Barat": "West Nusa\nTenggara", "Nusa Tenggara Timur": "East Nusa\nTenggara", "Jawa Barat": "West Java", "Jawa Tengah": "Central Java",
                      "Jawa Timur": "East Java", "Sumatera Utara": "North\nSumatra", "Sumatera Barat": "West\nSumatra", "Sumatera Selatan": "South\nSumatra", "Kalimantan Barat": "West\nKalimantan",
                      "Kalimantan Tengah": "Central\nKalimantan", "Kalimantan Selatan": "South\nKalimantan", "Kalimantan Timur": "East\nKalimantan", "Kalimantan Utara": "North\nKalimantan",
                      "Sulawesi Utara": "North\nSulawesi", "Sulawesi Tengah": "Central\nSulawesi", "Sulawesi Selatan": "South\nSulawesi", "Sulawesi Tenggara": "Southeast\nSulawesi", "Sulawesi Barat": "West\nSulawesi",
                      "Maluku Utara": "North\nMaluku", "Papua Barat": "West Papua"})
    island = {"Jawa": "Java", "Sumatera": "Sumatra"} if LANG == "en" else {}
    fig = canvas(1350, tr("Di Jawa, harga cabai rawit cenderung naik\nsaat pasokan ke Kramat Jati turun.\nDi luar Jawa, belum tentu",
                    "In Java, chili prices tend to rise when\nless chili reaches Kramat Jati.\nElsewhere, not always"),
                 tr("Apakah pola ini terlihat pada harga cabai rawit di tiap provinsi?\nKramat Jati adalah pasar induk di Jakarta.",
                    "Is the pattern visible in each province's bird's eye chili price?\nKramat Jati is a wholesale market in Jakarta."),
                 tr("Hasil perhitungan dari data harga Bank Indonesia (PIHPS) dan data pasokan\nKementerian Pertanian, Januari 2023 sampai Agustus 2026.",
                    "Calculated from Bank Indonesia price data (PIHPS) and Ministry of Agriculture\nsupply data, January 2023 to August 2026."))
    ax = fig.add_axes([0.06, 0.085, 0.88, 0.665]); ax.set_xlim(0, 100); ax.set_ylim(100, 0); ax.axis("off")
    for x, c, t in ((0, ORANGE, tr("Ya, terlihat jelas (16 provinsi)", "Yes, clearly (16 provinces)")), (45, LIGHT, tr("Tidak terlihat jelas (18 provinsi)", "Not clearly (18 provinces)"))):
        ax.add_patch(FancyBboxPatch((x + .4, 0.4), 3, 2.6, boxstyle="round,pad=0,rounding_size=.6", fc=c, ec="none")); ax.text(x + 5, 1.8, t, fontsize=18, va="center")
    y, cols, w, h, x0 = 7.5, 4, 18.1, 6.0, 25
    for g in ["Jawa", "Sumatera", "Bali, Nusa Tenggara", "Kalimantan", "Sulawesi", "Maluku, Papua"]:
        names = sorted(prov[prov.g == g].province_name, key=lambda n: (not d.lolos[n], n)); ok = sum(d.lolos[n] for n in names)
        two = "," in g
        ax.text(0, y + 0.4, island.get(g, g).replace(", ", ",\n"), fontsize=18, fontweight="bold", va="top", linespacing=1.1)
        ax.text(0, y + (7.7 if two else 5.0), tr(f"{ok} dari {len(names)}", f"{ok} of {len(names)}"), fontsize=17, color=MID, va="center")
        for i, n in enumerate(names):
            cx, cy = x0 + (i % cols) * (w + .6), y + (i // cols) * (h + .7)
            ax.add_patch(FancyBboxPatch((cx, cy), w, h, boxstyle="round,pad=0,rounding_size=.8", fc=ORANGE if d.lolos[n] else LIGHT, ec="none"))
            label = short.get(n, n).replace("Kalimantan ", "Kalimantan\n").replace("Sulawesi ", "Sulawesi\n").replace("Sumatera ", "Sumatera\n").replace("Bangka ", "Bangka\n")
            ax.text(cx + w / 2, cy + h / 2, label, ha="center", va="center", fontsize=15.5, color="white" if d.lolos[n] else INK, fontweight="bold" if d.lolos[n] else "normal", linespacing=1.05)
        y += -(-len(names) // cols) * (h + .7) + (3.2 if g.startswith("Bali") else 1.8)
    print("tinggi terpakai", y)
    fig.savefig(out / tr("cabai-kramat-jati-provinsi.png", "chili-provinces.png")); plt.close(fig)


def main():
    global LANG
    out = Path(sys.argv[1]); flags, _ = load("cabai_rawit")
    m = pd.read_csv(ROOT / "data/raw/statistik_terkini/pasar_induk_kramat_jati.csv", parse_dates=["month_start"])
    supply = m[m.jenis.str.contains("rawit")].groupby("month_start").pasokan_ton.sum()
    for LANG in ("id", "en"):
        chart_price(flags, out); chart_supply(flags, supply, out); chart_provinces(out)


if __name__ == "__main__":
    main()
