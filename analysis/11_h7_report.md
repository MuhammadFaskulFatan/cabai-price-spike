# H7: apakah panen nasional turun di bulan harga cabai melonjak?

Script: `analysis/h7_monthly_harvest.py`. Tabel: `analysis/tables/h7_*.csv`. Aturan: D-69, di-commit sebelum script dijalankan.

Data panen: Statistik Hortikultura BPS edisi 2020-2025, produksi nasional per bulan (72 bulan). Jumlah 12 bulan cocok dengan kolom Jumlah di setiap edisi (selisih maksimal 3 kuintal). Cabai merah = besar + keriting.

## Keputusan terhadap D-69

| Bagian | Cabai rawit | Cabai merah |
| --- | --- | --- |
| A. Panen lebih rendah berhubungan dengan harga lebih tinggi | **Didukung**: elastisitas kumulatif -0,56 (p 0,018), negatif di semua sensitivity | **Tidak terbukti**: -0,75 (p 0,15), tanda berubah tanpa trend |
| B. Panen turun di minimal dua pertiga lonjakan | **Tidak terpenuhi**: 3 dari 7 | **Tidak terpenuhi**: 1 dari 4 |

Karena bagian B tidak terpenuhi, "panen turun bersamaan" tidak boleh dipakai sebagai jawaban utama untuk semua lonjakan.

## Per lonjakan cabai rawit

| Lonjakan | Puncak (x harga biasanya) | Panen dibanding normal bulan itu | Kategori |
| --- | --- | --- | --- |
| Des 2020-Mei 2021 | 2,17 | -10,6% | turun |
| Nov-Des 2023 | 1,62 | -20,9% | turun |
| Jun-Jul 2022 | 1,53 | -6,5% | turun (tipis) |
| Jan-Apr 2025 | 1,47 | +14,5% | naik |
| Des 2021 | 1,32 | -0,7% | sekitar normal |
| Des 2025 | 1,29 | +11,8% | naik |
| Jan 2020 | 1,25 | +0,2% | sekitar normal |

Tiga lonjakan dengan puncak tertinggi adalah tiga yang panennya turun. Pola urutan ini terlihat setelah hasil keluar, bukan bagian dari aturan, dan hanya berdasarkan 7 kejadian.

## Surplus

Dalam 72 bulan, panen cabai rawit tidak pernah di bawah kebutuhan rata-rata sebulan. Rasio terendah 1,15 (Februari 2020, harga tidak melonjak) dan 1,19 di bulan lonjakan (Desember 2023: 91,0 ribu ton). Jadi status "surplus" tidak membedakan bulan harga melonjak dari bulan biasa.

## Keterbatasan

- Aturan tidak sepenuhnya buta: 38 bulan dari sumber sekunder sudah dilihat sebelum D-69 ditulis.
- Kebutuhan per bulan = kebutuhan setahun dibagi 12, dan belum memperhitungkan susut.
- Angka nasional; panen per provinsi per bulan tidak ada di buku ini. Lonjakan 2019 dan 2026 tidak tercakup.
- Normal = pola bulan kalender dan trend linear dari 6 tahun data.
- Hasil berupa asosiasi, bukan bukti sebab-akibat.
