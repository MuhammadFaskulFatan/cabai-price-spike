# Harga Cabai Melonjak di Tengah Surplus Produksi

**Baca ceritanya: [Bahasa Indonesia](https://muhammadfaskulfatan.github.io/projects/harga-cabai.html) | [English](https://muhammadfaskulfatan.github.io/projects/chili-prices.html)**

Kalau produksi cabai nasional cukup, kenapa harga tetap melonjak di banyak daerah?

Proyek ini menjawab pertanyaan itu dari data publik 2019-2026 untuk cabai merah dan cabai rawit di 34 provinsi. Ini portfolio project Business Analyst / Data Analyst yang dikerjakan end-to-end: problem framing, requirements, desain, pipeline data, validasi, uji hipotesis, skenario, dan rekomendasi. Setiap temuan bisa ditelusuri ke data, kode, dan keputusan di repository ini.

## Temuan utama

| Pertanyaan | Jawaban singkat | Laporan |
| --- | --- | --- |
| Kenapa harga tetap melonjak saat produksi surplus? | Panen yang banyak belum tentu sampai ke pasar. Di bulan pertama keempat lonjakan cabai rawit pada Jan 2023 - Agu 2026, pasokan ke Pasar Induk Kramat Jati 17-41% di bawah rata-rata tiga bulan sebelumnya, termasuk awal 2025 saat panen nasional di atas normal. Penyebab pasokan turun belum diketahui | [H8](analysis/12_h8_report.md) |
| Apakah satu pasar mewakili Indonesia? | Tidak sepenuhnya. Untuk rawit, hubungannya terlihat di 6 dari 6 provinsi Jawa, tetapi hanya 10 dari 28 provinsi luar Jawa | [H8](analysis/12_h8_report.md) |
| Apakah panen nasional turun saat harga melonjak? | Hanya di 3 dari 7 lonjakan rawit 2020-2025. Panen rawit tidak pernah di bawah kebutuhan rata-rata sebulan | [H7](analysis/11_h7_report.md) |
| Apakah hanya satu-dua daerah yang mengalami lonjakan? | Tidak. Rata-rata 25 dari 34 provinsi ikut melonjak saat harga rawit nasional melonjak | [H3](analysis/03_h3_report.md) |
| Apakah hujan berpengaruh? | Ikut berpengaruh untuk rawit: hujan yang lebih sedikit diikuti luas panen yang lebih kecil dan harga yang lebih tinggi beberapa bulan kemudian. Tetapi dari 10 lonjakan, 5 datang setelah bulan-bulan yang lebih basah | [H1](analysis/06_h1_report.md), [H1b](analysis/10_h1b_report.md), [H8](analysis/12_h8_report.md) |
| Apakah Lebaran pemicunya? | Bulan Idulfitri tidak terbukti lebih mahal. Harga di bulan-bulan sekitarnya sering tinggi, tetapi penyebabnya belum bisa dipisahkan | [H6](analysis/05_h6_report.md) |
| Apakah pedagang menahan harga? | Dari pedagang besar ke eceran, penurunan harga diteruskan hampir sama dengan kenaikan. Peran petani belum terbaca karena harga produsen PIHPS jarang diperbarui | [H2](analysis/02_h2_report.md) |
| Apakah petani menambah tanam setelah harga tinggi? | Tidak terbukti untuk rawit, baik di data tahunan maupun bulanan | [H5](analysis/04_h5_report.md), [H8](analysis/12_h8_report.md) |
| Berapa lama lonjakan rawit berlangsung? | 6 dari 9 lonjakan yang sudah selesai berlangsung 1-2 bulan. Lonjakan Sep-Okt 2026 belum dihitung karena data berhenti di Oktober | [H1b](analysis/10_h1b_report.md) |
| Bisakah lonjakan dideteksi lebih awal? | Untuk cabai merah sebagian, untuk cabai rawit belum | [H4](analysis/07_h4_report.md) |
| Berapa biayanya bagi rumah tangga? | Sekitar Rp 5,5 triliun (merah) dan Rp 10,3 triliun (rawit) selama bulan lonjakan Jan 2023 - Okt 2026, dengan anggapan jumlah yang dibeli tidak berubah | [Skenario what-if](analysis/08_scenario_report.md) |

Rekomendasi akhir (R1-R9) dan usulan yang sengaja ditahan ada di [rekomendasi akhir](analysis/09_final_recommendations.md). Setiap rekomendasi terlacak ke hipotesis atau skenario di [requirements traceability matrix](docs/06_requirements_traceability_matrix.md).

## Dokumen

Requirements dan desain:
- [Project charter](docs/00_project_charter.md) dan [alur kerja proyek](docs/00_project_workflow.md)
- [AS-IS process map rantai pasok](docs/01_as_is_process_map.md), [ERD core dataset](docs/02_erd_core_dataset.md), [data flow pipeline](docs/03_data_flow.md), [data dictionary](docs/04_data_dictionary.md)
- [Rencana analisis](docs/05_analysis_plan.md) dan [requirements traceability matrix](docs/06_requirements_traceability_matrix.md)
- [Decision log](docs/decision_log.md) (D-01 sampai D-75) dan [status proyek](docs/STATUS.md)

Data dan validasi:
- Laporan audit completeness di `pipeline/audit/reports/`
- Laporan transform di `pipeline/transform/reports/`
- [Laporan validasi](pipeline/validate/reports/validation_report.md): cek struktur core dataset, reconciliation tahunan, cross-check angka bulanan PIHPS, spot-check acak terhadap sumber, dan hold-out validation imputation

Analisis: [EDA](analysis/01_eda_report.md), laporan H1-H6, uji tambahan setelah publikasi case study (H1b, H7, H8), skenario, dan rekomendasi di `analysis/`; chart di `analysis/figures/`, tabel di `analysis/tables/`.

## Struktur repo

```
.
├── docs/            # charter, alur kerja, process map, ERD, data flow, data dictionary, rencana analisis, RTM, decision log
├── pipeline/
│   ├── extract/     # satu script per sumber, resumable, metadata extraction per file
│   ├── audit/       # laporan completeness per sumber x provinsi x bulan
│   ├── transform/   # agregasi bulanan, imputation, fitur cuaca dan kalender, integrasi core dataset
│   └── validate/    # cek struktur, reconciliation, cross-check, spot-check, hold-out
├── data/
│   ├── raw/         # hasil extract apa adanya, tidak pernah diedit
│   ├── interim/     # hasil antara (parquet tidak disimpan di git)
│   └── final/       # core dataset dan tabel dimensi
└── analysis/        # script uji hipotesis, laporan, chart, tabel
```

## Menjalankan

Diuji dengan Python 3.14.

```
pip install -r requirements.txt
```

Seluruh pipeline, dari extract sampai validate:

```
python -m pipeline.run
```

Per tahap: `python -m pipeline.run --stage extract` (atau `audit`, `transform`, `validate`). Data raw sudah ada di repository, sehingga tahap extract hanya menarik potongan yang belum ada. `--refresh` menarik ulang tanpa menimpa file raw lama. Extract Open-Meteo dibatasi kuota harian API dan bisa berjalan beberapa hari; script-nya resumable. Tahap transform termasuk hold-out validation imputation dan butuh sekitar 15 menit. Tahap validate mengirim beberapa request live ke sumber untuk spot-check (lewati dengan `python -m pipeline.validate.report --skip-live`).

Analisis dijalankan per script setelah core dataset tersedia di `data/final/`:

```
python -m analysis.eda
python -m analysis.h2_transmission
python -m analysis.h2_followup
python -m analysis.h3_disparity
python -m analysis.h5_cobweb
python -m analysis.h6_holidays
python -m analysis.h1_weather
python -m analysis.h1_exploratory_merah
python -m analysis.h4_early_warning
python -m analysis.scenario_whatif
python -m analysis.h1b_rain_short_term
python -m analysis.h7_monthly_harvest
python -m analysis.h8_supply_chain
python -m analysis.h8b_representative
python -m analysis.website_charts <folder tujuan>
```

## Sumber data

| Sumber | Isi | Periode |
| --- | --- | --- |
| [PIHPS Nasional, Bank Indonesia](https://www.bi.go.id/hargapangan) | Harga eceran, pedagang besar, dan produsen harian per provinsi; data mingguan dan bulanan untuk lead-lag dan cross-check | 2018 - Nov 2026 |
| [Open-Meteo Historical API](https://open-meteo.com/) | Curah hujan dan kelembapan harian di 74 lokasi kabupaten sentra (reanalysis, sekitar 25 km) | 1991 - Nov 2026 |
| [NOAA Oceanic Niño Index](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt) | El Niño / La Niña | 2018 - ASO 2026 |
| [BDSP Kementan](https://bdsp2.pertanian.go.id/bdsp/id/lokasi) | Produksi dan luas panen tahunan per provinsi dan kabupaten | 2018 - 2025 |
| [Buletin Konsumsi Pangan, Pusdatin Kementan](https://satudata.pertanian.go.id/) | Produksi bulanan nasional (realisasi SPH-BPS), prognosa produksi dan kebutuhan (Bapanas), konsumsi per kapita Susenas, jumlah penduduk BPS | Edisi 2020 - 2026 |
| Statistik Hortikultura, BPS | Produksi dan luas panen nasional per bulan | 2020 - 2025 |
| [Statistik Terkini Ekonomi Pertanian, Pusdatin Kementan](https://satudata.pertanian.go.id/) | Pasokan dan harga cabai per bulan di Pasar Induk Kramat Jati | Jan 2023 - Agu 2026 |
| Kalender hari besar | Idulfitri, Iduladha, Natal-Tahun Baru, cuti bersama; disusun sendiri dengan tingkat verifikasi per tanggal | 2018 - 2026 |

Tanggal extraction, request, dan hash setiap file raw dicatat di file metadata di sebelahnya (`*.meta.json`).

## Keterbatasan utama

Hasil analisis adalah asosiasi yang konsisten, bukan bukti kausal. Cuaca berasal dari reanalysis, bukan stasiun. Produksi per provinsi hanya tersedia tahunan; data bulanan hanya untuk tingkat nasional. Data pasokan hanya dari satu pasar induk di Jakarta. Harga produsen PIHPS jarang diperbarui. Angka redaman di skenario adalah asumsi, karena data intervensi tidak tersedia. Rincian per analisis ada di bagian keterbatasan setiap laporan.
