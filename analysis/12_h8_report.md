# H8: di mana rantai pasokan putus saat harga cabai melonjak?

Script: `analysis/h8_supply_chain.py`. Tabel: `analysis/tables/h8_*.csv`. Aturan: D-71, di-commit sebelum uji. Semua hasil adalah asosiasi.

## Yang didukung (p terkoreksi < 0,05 dan tanda tetap di semua spesifikasi)

| Mata rantai | Cabai rawit | Cabai merah |
| --- | --- | --- |
| Pasokan Kramat Jati -> harga Kramat Jati | -1,68 | -1,59 |
| Pasokan Kramat Jati -> harga eceran nasional | -0,49 | -0,71 |
| Hujan 3-6 bulan lalu -> luas panen | +0,10 per 1 SD | tidak terbukti (+0,06) |
| Luas panen -> harga eceran nasional | -0,63 (p terkoreksi 0,13) | -1,08 |

Untuk rawit, pasokan Kramat Jati (-0,74; p < 0,001) dan panen nasional (-0,68; p 0,007) sama-sama berhubungan dengan harga eceran dalam satu model (36 bulan). Korelasi keduanya setelah musim dan trend dikeluarkan -0,25, jadi catatan panen nasional tidak mencerminkan cabai yang masuk pasar induk.

## Lonjakan rawit yang punya data pasar induk (perubahan terhadap rata-rata 3 bulan sebelumnya, bulan pertama lonjakan)

| Lonjakan | Pasokan Kramat Jati | Panen nasional terhadap normal |
| --- | --- | --- |
| Nov-Des 2023 | -20% | -21% |
| Jan-Apr 2025 | -34% | +14% |
| Des 2025 | -16% | +12% |
| Mar 2026 | -29% | belum ada angka tetap |

Dari 11 bulan saat pasokan turun >= 10%, 6 bulan harga melonjak. Dari 30 bulan lain, 2 bulan (keduanya lanjutan lonjakan). Untuk cabai merah: 3 dari 11 dan 2 dari 30.

## Yang tidak terbukti

- Petani memperluas tanam setelah harga tinggi (harga 3-6 bulan sebelumnya -> luas panen): rawit tidak ada hubungan; merah searah tapi tidak lolos koreksi. Kesimpulan H5 tetap, sekarang dengan data bulanan.
- Hujan atau jumlah hari hujan >= 10 mm -> hasil per hektar.
- Hari hujan -> pasokan Kramat Jati di bulan yang sama (dugaan "hujan menghambat petik").
- Sebulan sebelum Lebaran -> harga, setelah pola bulan dan panen dikontrol: +1% sampai +2%, p > 0,7.

## Keterbatasan

- Kramat Jati hanya satu pasar induk di Jakarta, 44 bulan (Jan 2023-Agu 2026), dan pasokannya punya trend turun yang belum dijelaskan.
- Harga dan pasokan bisa saling memengaruhi.
- Satu lonjakan 2026 (Sep-Okt) belum tercakup edisi terakhir (September 2026).

## Tambahan: apakah Kramat Jati mewakili Indonesia? (D-73, D-74)

Script `analysis/h8b_representative.py`. Pasokan Kramat Jati diuji terhadap harga eceran di 34 provinsi.

| | Jawa | Luar Jawa |
| --- | --- | --- |
| Cabai rawit | 6 dari 6 provinsi lolos | 10 dari 28 lolos |
| Cabai merah | 6 dari 6 | 19 dari 28 |

Untuk rawit syarat D-73 tidak terpenuhi. Di Sumatera Utara, Sumatera Barat, Aceh, NTT, Maluku Utara, dan sebagian Sulawesi hubungannya tidak terlihat. Klaim untuk rawit dibatasi ke Jawa dan sekitarnya.
