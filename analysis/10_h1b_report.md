# H1b: uji tambahan setelah publikasi case study

> **Koreksi 24 Des 2026.** Hitungan "7 dari 10 lonjakan rawit selesai dalam 1-2 bulan" memasukkan lonjakan Sep-Okt 2026, padahal data berhenti di Oktober sehingga lonjakan itu belum bisa disebut selesai. Yang benar: 6 dari 9.

Script: `analysis/h1b_rain_short_term.py`. Tabel: `analysis/tables/h1b_*.csv`. Chart: `analysis/figures/h1b_rain_before_spikes.png`. Rencana dan aturan keputusan: D-67, ditulis dan di-commit sebelum script dijalankan.

Latar: review case study menemukan dua celah.
- H1 menguji pengaruh hujan 1-4 bulan kemudian terhadap harga produsen. Penjelasan yang paling sering didengar publik dan disampaikan pemerintah adalah hujan yang langsung merusak panen, jadi efek di bulan yang sama dan sebulan kemudian belum diuji.
- Pertanyaan inti proyek (surplus produksi vs harga melonjak) belum menampilkan angka surplusnya.

**Ringkasan keputusan:**
- Cabai rawit: hujan yang lebih basah dari normal **tidak menaikkan** harga pedagang besar dan eceran dalam waktu dekat. Menurut aturan D-67 hasilnya **dibantah**: harga justru sekitar 8-11% lebih rendah. Namun arah ini tidak bertahan setelah guncangan nasional diserap (FE tahun-bulan), jadi yang aman disimpulkan hanya "tidak ada bukti hujan berlebih menaikkan harga".
- Cabai rawit, sisi kering: **tidak terbukti** menurut aturan utama (p 0,055 dan 0,092), tetapi dummy bulan kering (anomali < -1) signifikan: harga pedagang besar +17,9% dan eceran +13,3%. Arahnya sama dengan H1.
- Cabai merah: tidak ada hubungan hujan jangka pendek yang signifikan, baik basah maupun kering.
- Lonjakan nasional **tidak** didahului pola hujan yang sama. Dari 10 lonjakan rawit, 5 didahului 4 bulan yang lebih basah dari normal, 3 lebih kering (2 di antaranya tipis di batas kategori), dan 2 sekitar normal. Rata-rata hujan sebelum lonjakan tidak berbeda dari bulan lain.
- Menurut prognosa Bapanas, produksi tahunan 2022-2026 sekitar 1,4-1,7 kali kebutuhan, dan produksi melebihi kebutuhan di setiap bulan. Sebagian besar angka bulanan itu adalah proyeksi, bukan realisasi.
- Lonjakan nasional rawit biasanya selesai dalam 1-2 bulan (7 dari 10), cabai merah lebih lama (median 5 bulan).

## A. Hujan jangka pendek: bulan yang sama dan sebulan sebelumnya

Model sama dengan H1, kecuali lag dan outcome: log harga pada `rain_anomaly` lag 0 dan 1 plus kuadratnya, FE provinsi, FE month-of-year, trend linear, ONI, SE Driscoll-Kraay (maxlags 6). Provinsi bertitik sentra, tier `main`, Jan 2019 - Okt 2026. Efek = efek kumulatif lag 0-1 dibanding anomali 0.

| Komoditas | Harga | n | Kering, anomali -1,5 | p | Basah, anomali +1,5 | p |
| --- | --- | --- | --- | --- | --- | --- |
| Cabai merah | pedagang besar | 1.302 | +10,2% | 0,090 | -1,9% | 0,741 |
| Cabai merah | eceran | 1.302 | +7,3% | 0,158 | -1,2% | 0,804 |
| Cabai merah | produsen (pembanding) | 1.302 | +9,0% | 0,183 | -5,2% | 0,422 |
| Cabai rawit | pedagang besar | 1.395 | +10,5% | 0,055 | **-10,7%** | **0,021** |
| Cabai rawit | eceran | 1.395 | +7,7% | 0,092 | **-8,4%** | **0,041** |
| Cabai rawit | produsen (pembanding) | 1.302 | +11,8% | 0,139 | **-12,0%** | **0,026** |

**Sensitivity** (efek di -1,5 / +1,5, p dalam kurung):

| Komoditas | Harga | (a) winsorize 1/99 | (d) FE tahun-bulan | Lag 0-4 |
| --- | --- | --- | --- | --- |
| Cabai merah | pedagang besar | +11,9% (0,06) / -1,3% (0,84) | +1,6% (0,57) / -2,1% (0,09) | +21,6% (0,06) / -4,2% (0,47) |
| Cabai merah | eceran | +8,6% (0,14) / -0,7% (0,89) | +0,8% (0,74) / -1,7% (0,23) | +18,4% (0,06) / -3,7% (0,46) |
| Cabai rawit | pedagang besar | +13,6% (0,007) / -9,7% (0,06) | +2,9% (0,34) / -2,0% (0,45) | +14,4% (0,08) / -11,9% (0,05) |
| Cabai rawit | eceran | +10,2% (0,02) / -7,6% (0,10) | +0,6% (0,80) / -0,4% (0,87) | +11,3% (0,08) / -9,8% (0,06) |

Sensitivity (c) tanpa bulan imputasi identik dengan spesifikasi utama untuk pedagang besar dan eceran (tidak ada bulan imputasi di sampel ini).

**Dummy kategori** (efek kumulatif lag 0-1 dari bulan kering < -1 atau basah > +1, dibanding bulan lain):

| Komoditas | Harga | Kering (porsi bulan) | p | Basah (porsi bulan) | p |
| --- | --- | --- | --- | --- | --- |
| Cabai merah | pedagang besar | +13,9% (14%) | 0,10 | +4,9% (25%) | 0,62 |
| Cabai merah | eceran | +11,2% | 0,14 | +4,7% | 0,58 |
| Cabai rawit | pedagang besar | **+17,9%** (15%) | **< 0,001** | -5,3% (22%) | 0,43 |
| Cabai rawit | eceran | **+13,3%** | **0,003** | -4,2% | 0,45 |

**Keputusan terhadap aturan D-67:**

| Komoditas | Harga | Hujan berlebih menaikkan harga dalam waktu dekat | Kering menaikkan harga dalam waktu dekat |
| --- | --- | --- | --- |
| Cabai merah | pedagang besar | Tidak terbukti | Tidak terbukti |
| Cabai merah | eceran | Tidak terbukti | Tidak terbukti |
| Cabai rawit | pedagang besar | **Dibantah** (-10,7%, p 0,02) | Tidak terbukti (p 0,055; dummy kering signifikan) |
| Cabai rawit | eceran | **Dibantah** (-8,4%, p 0,04) | Tidak terbukti (p 0,092; dummy kering signifikan) |

Catatan untuk membaca keputusan "dibantah": aturan D-67 hanya mensyaratkan efek negatif yang signifikan di spesifikasi utama. Efek itu mengecil ke sekitar nol di FE tahun-bulan, dan dummy basah tidak signifikan. Jadi hasil yang kokoh adalah tidak adanya kenaikan harga setelah bulan yang lebih basah, bukan penurunan harga.

### Pemeriksaan pendukung (di luar aturan D-67): bulan cuaca ekstrem

`rain_is_extreme` dari audit cuaca (lokasi sentra dengan |z| >= 3 atau hujan harian > 300 mm) di lag 0-1:
- Cabai merah: bulan ekstrem diikuti harga pedagang besar +34,0% (p < 0,001) dan eceran +31,7% (p < 0,001). Setelah FE tahun-bulan, efeknya tinggal +4,8% (p 0,18) dan +8,1% (p 0,01). Membuang satu provinsi mana pun tidak menghilangkan efek di spesifikasi utama (+25% sampai +45%).
- Cabai rawit: tidak signifikan (-6,1% dan -5,3%).
- Bulan ekstrem merah bercampur antara sangat basah dan sangat kering (contoh: Desember 2023 di Jawa Barat, Jawa Tengah, dan Lampung adalah ekstrem kering; Januari 2024 di Sumatera Selatan dan Kalimantan Selatan ekstrem basah). Hasil ini tidak bisa dibaca sebagai "hujan deras menaikkan harga".

## B. Hujan sebelum tiap lonjakan nasional (deskriptif)

Indeks nasional = rata-rata `rain_anomaly` provinsi bertitik sentra, berbobot produksi tahunan (2026 memakai bobot 2025). Angka = rata-rata indeks 4 bulan sebelum bulan pertama lonjakan. Kategori: lebih kering < -0,25, lebih basah > +0,25.

![Hujan sebelum tiap lonjakan](figures/h1b_rain_before_spikes.png)

| Komoditas | Lonjakan | Bulan | Puncak (x median 12 bulan) | Hujan 4 bulan sebelumnya (per bulan) | Rata-rata | Kategori |
| --- | --- | --- | --- | --- | --- | --- |
| Cabai rawit | Jul-Nov 2019 | 5 | 1,78 | +0,47, +0,22, -0,54, -0,44 | -0,07 | sekitar normal |
| Cabai rawit | Jan 2020 | 1 | 1,25 | -0,52, -0,73, -1,44, -0,38 | -0,77 | lebih kering |
| Cabai rawit | Des 2020-Mei 2021 | 6 | 2,17 | +0,88, +0,82, +0,94, +0,34 | +0,74 | lebih basah |
| Cabai rawit | Des 2021 | 1 | 1,32 | +1,49, +1,13, +0,14, +0,96 | +0,93 | lebih basah |
| Cabai rawit | Jun-Jul 2022 | 2 | 1,53 | +0,12, +0,44, -0,02, +0,70 | +0,31 | lebih basah |
| Cabai rawit | Nov-Des 2023 | 2 | 1,62 | +0,46, -0,25, -0,49, -0,78 | -0,27 | lebih kering (tipis) |
| Cabai rawit | Jan-Apr 2025 | 4 | 1,47 | +0,62, -0,17, +0,48, +0,99 | +0,48 | lebih basah |
| Cabai rawit | Des 2025 | 1 | 1,29 | +1,45, +0,91, +0,41, +0,67 | +0,86 | lebih basah |
| Cabai rawit | Mar 2026 | 1 | 1,28 | +0,67, -0,73, -0,53, +0,24 | -0,09 | sekitar normal |
| Cabai rawit | Sep-Okt 2026 | 2 | 1,46 | +0,11, -0,20, -0,60, -0,43 | -0,28 | lebih kering (tipis) |
| Cabai merah | Jun-Okt 2019 | 5 | 1,87 | +0,47, -0,01, +0,28, -0,21 | +0,13 | sekitar normal |
| Cabai merah | Nov 2020-Apr 2021 | 6 | 1,59 | +0,72, +0,26, +0,71, +0,46 | +0,54 | lebih basah |
| Cabai merah | Mar 2022 | 1 | 1,31 | +0,09, +0,06, -0,28, -0,36 | -0,12 | sekitar normal |
| Cabai merah | Mei-Sep 2022 | 5 | 1,94 | -0,28, -0,36, -0,23, -0,15 | -0,25 | lebih kering (tipis) |
| Cabai merah | Nov 2023-Mar 2024 | 5 | 1,61 | +0,38, +0,08, -0,86, -0,70 | -0,28 | lebih kering (tipis) |
| Cabai merah | Okt 2026 | 1 | 1,52 | +0,33, -0,34, -0,59, -0,16 | -0,19 | sekitar normal |

Pembanding (uji permutasi bulan awal lonjakan, 10.000 ulangan, seed 2026; keterangan, bukan uji keputusan):

| Komoditas | Lonjakan | Rata-rata hujan 4 bulan sebelum lonjakan | Rata-rata untuk bulan lain | p permutasi |
| --- | --- | --- | --- | --- |
| Cabai merah | 6 | -0,03 | +0,13 | 0,32 |
| Cabai rawit | 10 | +0,19 | +0,19 | 0,96 |

Periode 2019-2026 rata-rata sedikit lebih basah dari normal 1991-2020, jadi pembandingnya juga positif.

Menurut aturan D-67, narasi "kemarau mendahului sebagian besar lonjakan" tidak boleh dipakai: untuk rawit hanya 3 dari 10, untuk merah 2 dari 6, dan hampir semuanya tipis di batas kategori. Satu-satunya yang jelas kering adalah rawit Januari 2020.

## C. Angka surplus menurut prognosa Bapanas

Sumber: tabel Prognosa Cabai Besar dan Cabai Rawit di Buletin Konsumsi Pangan Nomor 1 (Pusdatin Kementan), 2022-2026. Kebutuhan = konsumsi rumah tangga + horeka dan warung + industri. Cabai besar dipakai untuk `cabai_merah` (D-28).

| Tahun | Komoditas | Produksi (ton) | Kebutuhan (ton) | Produksi / kebutuhan | Bulan produksi > kebutuhan |
| --- | --- | --- | --- | --- | --- |
| 2022 | Cabai besar | 1.385.035 | 1.010.154 | 1,37 | 12 dari 12 |
| 2022 | Cabai rawit | 1.453.801 | 970.778 | 1,50 | 12 dari 12 |
| 2023 | Cabai besar | 1.300.179 | 936.373 | 1,39 | 12 dari 12 |
| 2023 | Cabai rawit | 1.488.823 | 918.842 | 1,62 | 12 dari 12 |
| 2024 | Cabai besar | 1.351.079 | 988.990 | 1,37 | 12 dari 12 |
| 2024 | Cabai rawit | 1.415.270 | 981.382 | 1,44 | 12 dari 12 |
| 2025 | Cabai besar | 1.453.598 | 876.971 | 1,66 | 12 dari 12 |
| 2025 | Cabai rawit | 1.642.474 | 958.517 | 1,71 | 12 dari 12 |
| 2026 | Cabai besar | 1.497.466 | 929.274 | 1,61 | 12 dari 12 |
| 2026 | Cabai rawit | 1.592.127 | 913.615 | 1,74 | 12 dari 12 |

Cara membaca:
- Hanya produksi Januari-Maret yang berupa realisasi (SPH-BPS). Bulan lain berupa perkiraan dari luas tanam, target Renstra, atau sebaran rata-rata tahun-tahun sebelumnya (catatan kaki tiap tabel; lihat juga `pipeline/audit/reports/buletin_audit.md`). Karena itu neraca bulanan di prognosa tidak bisa menangkap kekurangan akibat cuaca atau gagal panen di bulan tertentu.
- Total dihitung ulang dari 12 baris bulanan dan cocok dengan baris Total di setiap tabel (selisih pembulatan maksimal 1 ton).

## D. Lama lonjakan

| Tingkat | Komoditas | Jumlah episode | Median (bulan) | Rata-rata | Terlama | 1-2 bulan | Lebih dari 3 bulan |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nasional | Cabai merah | 6 | 5 | 3,8 | 6 | 33% | 67% |
| Nasional | Cabai rawit | 10 | 2 | 2,5 | 6 | 70% | 30% |
| Provinsi | Cabai merah | 312 | 2 | 2,8 | 8 | 59% | 32% |
| Provinsi | Cabai rawit | 339 | 2 | 2,6 | 8 | 60% | 27% |

## Temuan yang terbukti

1. Hujan yang lebih basah dari normal di daerah sentra tidak diikuti kenaikan harga pedagang besar maupun eceran di bulan yang sama dan sebulan kemudian, untuk kedua komoditas. Untuk rawit, harga malah cenderung lebih rendah, tetapi arah ini tidak kokoh.
2. Bulan yang jauh lebih kering dari normal (anomali < -1) diikuti harga rawit yang lebih tinggi dalam waktu dekat: pedagang besar +17,9%, eceran +13,3%. Ini sejalan dengan H1.
3. Lonjakan harga nasional tidak didahului pola hujan yang sama. Separuh lonjakan rawit datang setelah musim yang lebih basah, termasuk lonjakan terbesar (Maret 2021, 2,17 kali harga normal). Jadi temuan H1 (kering menaikkan harga produsen rata-rata sekitar 13%) menjelaskan naik-turun harga secara umum, tetapi tidak menjelaskan sebagian besar lonjakan besar.
4. Di atas kertas, produksi selalu melebihi kebutuhan, baik setahun maupun per bulan. Angka bulanannya sebagian besar proyeksi.
5. Lonjakan rawit nasional biasanya singkat (median 2 bulan), cabai merah lebih lama (median 5 bulan).

## Dugaan yang perlu verifikasi

1. Lonjakan setelah musim basah (2020-2021, akhir 2021, 2025) mungkin datang dari hal yang tidak tertangkap hujan bulanan, seperti penyakit tanaman, banjir lokal, atau panen yang tidak bisa dipetik. Uji kelembapan di lampiran H1 tidak mendukung dugaan penyakit, tetapi kelembapan bulanan dari reanalysis bukan ukuran yang tepat. Verifikasi: data serangan OPT atau puso per kabupaten, dan produksi bulanan SPH-BPS.
2. Bulan cuaca ekstrem (basah maupun kering) di sentra cabai merah diikuti harga yang jauh lebih tinggi, tetapi sebagian besar efek itu ikut hilang setelah guncangan nasional diserap. Bisa jadi cuaca ekstrem hanya kebetulan jatuh di bulan lonjakan nasional.
3. Selisih produksi dan kebutuhan di prognosa yang besar (1,4-1,7 kali) menimbulkan pertanyaan apakah produksi, susut, atau kebutuhan sudah tercatat lengkap. Proyek ini tidak bisa menjawabnya.

## Keterbatasan

- Sama dengan H1: cuaca dari reanalysis Open-Meteo (sekitar 25 km), produksi hanya tahunan, hasil berupa asosiasi.
- Bagian B hanya 6 dan 10 kejadian, jadi dibaca sebagai gambaran, bukan uji.
- Prognosa Bapanas tersedia mulai 2022 (D-23).

## So what

Penjelasan yang paling sering terdengar, bahwa hujan deras merusak panen lalu harga melonjak, tidak terlihat di data bulanan proyek ini, baik dalam waktu dekat maupun beberapa bulan kemudian. Kekeringan memang mendorong harga rawit naik, tetapi lonjakan besar tidak punya satu pola cuaca yang sama: sebagian datang setelah kemarau, sebagian lagi setelah musim basah.

Artinya, pertanyaan "surplus tapi kenapa mahal" baru terjawab sebagian. Yang terbukti: lonjakan bersifat nasional dan serentak, paling tajam di daerah penghasil, tidak didorong Lebaran, dan di atas kertas produksi selalu cukup. Yang belum terjawab: apa yang membuat panen di banyak daerah turun bersamaan. Untuk itu dibutuhkan data panen bulanan per daerah, yang belum tersedia untuk umum.
