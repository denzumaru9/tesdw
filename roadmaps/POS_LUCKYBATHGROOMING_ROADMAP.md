# Roadmap Pengerjaan — POS Luckybathgrooming

Roadmap resmi terdiri dari Tahap 0–12. Tahapan dapat berjalan paralel jika aman, tetapi acceptance gate tetap harus dipenuhi.

## Tahap 0 — Inisialisasi dan spesifikasi
- Tetapkan ruang lingkup, aturan, command, dan struktur dokumentasi.
- Catat enam lembar Excel sebagai sumber proses bisnis.
- Pisahkan fakta workbook, keputusan pemilik, dan rekomendasi teknis.
- Hasil: README, ROADMAP, RULES, COMMANDS, daftar pertanyaan bisnis.

## Tahap 1 — Analisis proses bisnis dan validasi aturan
- Petakan alur grooming, penitipan, pembayaran, kas, laporan, kalender, dan upah.
- Validasi tarif VIP/Normal, aturan durasi 24 jam sejak check-in, layanan tambahan, pembayaran parsial, dan dasar HPP.
- Tetapkan alur Pengaturan HPP: Admin memasukkan persentase satu kali; sistem menerapkan otomatis pada jasa grooming untuk transaksi baru; perubahan berikutnya hanya berlaku ke transaksi setelah perubahan; snapshot HPP historis tidak berubah. HPP tidak berlaku pada add-on. Nilai 30% dari workbook hanya referensi historis.
- Konfirmasi tarif pekerja per ekor dan kebutuhan multi-kucing per transaksi.
- Tetapkan `nota vanilla.pdf` sebagai referensi format faktur standar: identitas/logo usaha, alamat, telepon, email, customer, nama kucing (bisa lebih dari satu), judul faktur, tabel No/Kode/Nama/Satuan/Qty/Harga/Jumlah, subtotal, biaya tambahan seperti ongkos kirim, dan total.
- Rincian pembayaran, metode, sisa, serta status pembayaran ditampilkan bila relevan.
- Hasil: spesifikasi bisnis tervalidasi dan kamus data.

## Tahap 2 — Fondasi Android
- Buat proyek Android Kotlin + Jetpack Compose.
- Tetapkan arsitektur berlapis: UI, domain/use cases, data/repository.
- Siapkan dependency injection, navigasi, tema, format Rupiah, dan penanganan error.
- Tetapkan minimum Android SDK setelah kompatibilitas perangkat ditentukan.
- Siapkan antarmuka printer (printer abstraction) agar modul transaksi tidak bergantung pada merek/model printer.
- Hasil: aplikasi dapat dibangun dan dijalankan pada emulator/perangkat.

## Tahap 3 — Database lokal dan keamanan
- Implementasikan Room/SQLite dan skema awal.
- Entitas: users, customers, cats, services, rooms, transactions/orders, transaction_items, payments, expenses, employees, wages, settings, audit_logs.
- Satu transaksi induk dapat memuat beberapa item dengan kategori grooming, penitipan, dan lainnya; setiap item menyimpan kategori, deskripsi, kuantitas, harga, subtotal, serta relasi operasional yang diperlukan.
- Pembayaran, nomor transaksi, dan total tagihan berada pada transaksi induk; item penitipan tetap terhubung ke data reservasi/check-in/checkout dan kalender.
- Simpan snapshot nama layanan, harga, jumlah, diskon, total, dan rincian pembayaran pada transaksi agar nota lama tidak berubah ketika master harga diedit.
- Terapkan transaksi database atomik, validasi, migrasi skema, dan indeks.
- Implementasikan login lokal dengan akun bernama untuk setiap pengguna dan kontrol hak akses berbasis peran.
- Admin memiliki akses penuh untuk mengelola seluruh aplikasi, master data, pengguna/kasir, harga, laporan, keuangan, pengaturan, backup/restore, dan printer.
- Kasir memakai akun individual; boleh menjalankan transaksi, mencatat pembayaran, melihat/mencetak nota, serta menambahkan customer dan kucing. Kasir tidak boleh mengubah pengaturan admin, master data/harga, laporan laba-rugi/pendapatan dan laporan bulanan/tahunan, backup/restore, atau akun/hak akses pengguna lain. Kasir boleh mengakses serta menginput pengeluaran harian untuk pemeriksaan Admin.
- Simpan identitas akun kasir pada setiap transaksi dan catatan pembayaran agar aktivitas dapat ditelusuri.
- Hasil: database stabil, migrasi teruji, akses dasar berfungsi.

## Tahap 4 — Master data
- Customer dan kontak; profil kucing; layanan dan harga; tipe kamar dan kapasitas; karyawan dan pengaturan upah.
- Pengaturan identitas usaha untuk nota/laporan: nama usaha, alamat, telepon, email, dan nomor rekening bank; simpan nilai aktual secara lokal.
- Admin mengatur tarif upah dan aturan alokasi/distribusi pekerja.
- Pengaturan printer: jenis koneksi yang didukung, perangkat terpasang, lebar kertas 58/80 mm jika kompatibel, jumlah salinan, dan opsi cetak otomatis/manual.
- Pengelolaan akun pengguna/kasir oleh admin: nama pengguna unik dan pengaturan akses akun.
- Hasil: CRUD master data dan validasi duplikasi.

## Model transaksi gabungan (berlaku untuk Tahap 5–7)
- Kasir membuat satu transaksi induk dan menambahkan satu atau lebih item: grooming, penitipan, dan lainnya, termasuk kombinasi kategori dalam transaksi yang sama.
- Semua item tampil dalam satu ringkasan, satu nomor transaksi, satu total tagihan, satu riwayat pembayaran, dan satu nota/bill gabungan.
- Setiap item tetap mempertahankan kategori dan rincian operasionalnya agar laporan, HPP, kalender, okupansi, dan upah dapat dihitung sesuai jenisnya.
- Item lainnya dapat berupa produk atau jasa di luar grooming/penitipan; nama, kuantitas, dan harga dicatat tanpa mengarang jenis atau tarif.

## Tahap 5 — Modul item grooming
- Nomor transaksi otomatis; customer, satu atau lebih kucing, layanan, treatment, transport.
- Hitung subtotal dan total; sistem mengambil persentase HPP aktif dari Pengaturan HPP dan menghitung otomatis HPP pada jasa grooming saja (bukan add-on). Simpan snapshot persentase, dasar hitung, dan nominal HPP agar perubahan konfigurasi tidak mengubah transaksi lama.
- Riwayat pembayaran dan nota.
- Sediakan pratinjau nota, cetak ulang, serta ekspor/simpan nota PDF.
- Gunakan format faktur standar dari `nota vanilla.pdf`: header logo/nama usaha dan kontak; customer; nama satu atau lebih kucing; judul faktur; tabel No, Kode, Nama, Satuan, Qty, Harga, Jumlah; subtotal; biaya tambahan (misalnya ongkos kirim) bila ada; dan total.
- Nomor/tanggal transaksi, diskon bila ada, rincian pembayaran, metode, sisa, dan status pembayaran ikut ditampilkan bila tersedia/relevan.
- Hasil: transaksi grooming end-to-end dan uji hitung/cetak.

## Tahap 6 — Modul item penitipan
- Reservasi, check-in, perubahan jadwal, checkout, dan pembatalan.
- Pilih tipe kamar dan validasi kapasitas/bentrok.
- Hitung durasi sejak timestamp check-in: setiap 24 jam penuh adalah satu hari tagihan; sisa 6 jam atau lebih menambah satu hari tagihan, sedangkan sisa kurang dari 6 jam tidak menambah hari. Validasi kapasitas kamar yang dapat diatur Admin.
- Tambahan makanan, vitamin/obat, grooming, transport; pembayaran bertahap.
- Sediakan bill penitipan: estimasi/tagihan berjalan dan bill final saat checkout, dengan riwayat pembayaran serta sisa tagihan.
- Sediakan pratinjau, cetak ulang, dan PDF.
- Hasil: siklus penitipan end-to-end dan uji kalender/biaya/cetak.

## Tahap 7 — Keuangan dan kas
- Catat pendapatan grooming, penitipan, transport, dan lainnya.
- Catat HPP grooming, biaya langsung, dan pengeluaran operasional dengan klasifikasi yang benar.
- Kasir dapat menginput pengeluaran harian beserta bukti/referensi; status awal menunggu pemeriksaan Admin. Admin memeriksa, menyetujui/menolak dengan alasan, dan seluruh keputusan diaudit.
- Admin dapat memasukkan pengeluaran/penggunaan dana dengan tanggal, kategori, uraian, nominal, metode/sumber dana, dan identitas pencatat.
- Sediakan pencatatan modal awal/tambahan dan penggunaan/alokasi/penarikan modal secara terpisah dari pendapatan dan beban.
- Bedakan laporan laba-rugi dari arus kas; setoran modal bukan pendapatan dan penggunaan dana tidak otomatis menjadi beban.
- Pisahkan kas tunai dan transfer.
- Hubungkan transaksi operasional ke buku kas tanpa pencatatan ganda.
- Koreksi melalui reversal/penyesuaian dengan audit trail.
- Hasil: saldo, pengeluaran, modal, dan rekap keuangan dapat direkonsiliasi.

## Tahap 8 — Kalender dan okupansi
- Kalender bulanan dan tampilan per kamar.
- Status reservasi, terisi, checkout, dan batal.
- Peringatan bentrok dan kapasitas penuh.
- Hasil: kalender konsisten dengan transaksi penitipan.

## Tahap 9 — Pengupahan
- Rekap kucing menginap per periode/pekerja sesuai aturan yang disetujui.
- Hitung subtotal, kasbon, transport, dan total upah.
- Tarif dapat diatur; Rp5.000/ekor dari workbook hanya nilai referensi historis.
- Hasil: rincian upah dan laporan periode.

## Tahap 10 — Dashboard dan laporan
- Sediakan laporan harian, bulanan, dan tahunan khusus Admin untuk seluruh ringkasan keuangan dan laba-rugi. Kasir hanya dapat mengakses laporan/catatan pengeluaran harian.
- Hitung laba/rugi berdasarkan pendapatan, HPP/biaya langsung, dan beban operasional; tampilkan rumus dan rincian sumber.
- Tampilkan laporan arus kas/penerimaan/pengeluaran secara terpisah dari laba-rugi.
- Tampilkan ringkasan modal awal/tambahan dan penggunaan/alokasi/penarikan modal secara terpisah.
- Laporan grooming, penitipan, okupansi, pembayaran tertunggak, pengeluaran, dan upah.
- Admin dapat menelusuri transaksi dan catatan biaya pembentuk angka laporan.
- Ekspor PDF dan format spreadsheet.
- Laporan dapat dipratinjau, disimpan sebagai PDF, dan dicetak melalui layanan cetak Android bila tersedia.
- Hasil: laporan dapat ditelusuri ke transaksi sumber.

## Tahap 11 — Backup, restore, dan ketahanan offline
- Ekspor backup database ke lokasi pilihan pengguna.
- Impor/restore dengan validasi dan konfirmasi.
- Strategi backup sebelum migrasi.
- Uji aplikasi saat perangkat restart dan tanpa koneksi internet.
- Dokumentasikan risiko kehilangan perangkat/file.
- Hasil: backup/restore terbukti berfungsi.

## Tahap 12 — Pengujian penerimaan dan rilis APK
- Uji unit rumus/use case; integrasi database, transaksi atomik, migrasi, dan relasi.
- Uji UI alur kasir.
- Uji offline, input salah, pembayaran parsial, pembatalan, dan restore.
- Uji satu nota/bill gabungan yang memuat grooming, penitipan, dan item lainnya sekaligus; uji juga transaksi yang hanya memuat satu kategori.
- Uji cetak ulang, PDF, dan koneksi printer yang didukung.
- Uji kondisi printer mati/tidak terhubung: transaksi tetap tersimpan dan nota tetap dapat dicetak kemudian.
- Rekonsiliasi laporan dengan sampel workbook.
- Build release APK, catat versi, checksum, dan panduan instalasi.
- Hasil: acceptance checklist lulus dan APK siap dipasang.

## Kriteria selesai proyek
- Seluruh modul wajib berfungsi tanpa internet.
- Tidak ada transaksi hilang atau tercatat ganda.
- Rumus keuangan teruji dan dapat ditelusuri.
- Kalender mencerminkan okupansi sebenarnya.
- Faktur standar mengikuti `nota vanilla.pdf` dan satu nota/bill gabungan dapat memuat item grooming, penitipan, dan lainnya; dapat dipratinjau, dicetak, dicetak ulang, dan disimpan sebagai PDF.
- Gangguan printer tidak menggagalkan transaksi.
- Backup dan restore berhasil diuji.
- APK release berhasil dibangun dan diuji pada perangkat target.
- Dokumentasi penggunaan dan pemulihan tersedia.

Perubahan ruang lingkup harus dicatat; jangan menghapus kebutuhan lama tanpa persetujuan pemilik.


## Ketentuan lintas-modul tambahan (keputusan pemilik)
- Relasi customer-kucing: satu customer dapat memiliki banyak kucing; setiap kucing memiliki customer_id. Kasir dapat menambahkan customer dan kucing, lalu memilih kucing milik customer saat transaksi. Riwayat operasional dikaitkan ke keduanya.
- Peran Admin/Kasir: Admin memiliki akses penuh. Kasir memakai akun individual dan boleh menjalankan transaksi, memilih item, menerima/mencatat pembayaran, melihat/mencetak nota, serta menambahkan customer dan kucing. Kasir tidak boleh mengubah pengaturan admin, master data/harga, laporan administratif, backup/restore, atau akun pengguna.
- Semua tarif/harga dikelola Admin: grooming, HPP grooming, penitipan VIP/Normal, ongkos kirim/biaya tambahan, produk dan layanan lainnya. Admin mengatur kode, nama, satuan, harga, dan status item. Kasir memilih item aktif; tidak boleh mengubah harga.
- Snapshot transaksi wajib menyimpan nilai historis item, persentase HPP, dasar perhitungan, dan nominal HPP yang berlaku agar perubahan master/Pengaturan HPP tidak mengubah transaksi/nota lama.
- Pengaturan HPP: persentase dimasukkan Admin melalui menu khusus dan diterapkan otomatis pada transaksi grooming baru; perubahan hanya berlaku setelah waktu perubahan disimpan. Kasir tidak dapat mengubahnya.
- Durasi penitipan dimulai dari timestamp check-in; setiap 24 jam penuh dihitung satu hari tagihan. Sisa durasi 6 jam atau lebih (termasuk tepat 6 jam) menambah satu hari tagihan; sisa kurang dari 6 jam tidak menambah hari.
- Metode pembayaran yang dapat diaktifkan/dikonfigurasi Admin: cash, transfer, QRIS. Satu transaksi mendukung DP, pelunasan bertahap, dan kombinasi metode; sistem menghitung jumlah dibayar, sisa, dan status.
- Kasir hanya boleh memproses pembatalan/refund setelah persetujuan Admin; catat pemohon/pelaksana, approver, alasan, nominal, waktu, metode/referensi.
- Perubahan tanggal penitipan setelah DP: sistem menghitung ulang biaya; perlakuan atas kelebihan pembayaran sepenuhnya diputuskan Admin berdasarkan kondisi transaksi, tanpa kredit/refund otomatis; keputusan wajib diaudit.


### Ketentuan tambahan laporan dan pengeluaran
- Laporan harian, bulanan, dan tahunan hanya dapat diakses Admin.
- Kasir dapat memasukkan pengeluaran harian yang menunggu pemeriksaan Admin; hanya pengeluaran yang disetujui masuk laporan final. Admin memasukkan pengeluaran dan catatan penggunaan/modal; klasifikasi harus membedakan beban, persediaan, aset, setoran/penarikan modal, dan perpindahan dana.
- Laba-rugi tidak boleh menyamakan seluruh arus kas keluar dengan beban atau setoran modal dengan pendapatan.

## Ketentuan basis pendapatan dan modal
- Pendapatan dicatat berdasarkan tanggal uang diterima (basis kas), termasuk DP dan pembayaran sebagian; sisa tagihan yang belum dibayar ditampilkan terpisah.
- Refund yang benar-benar dibayar menjadi pengurang penerimaan pada tanggal refund dan harus tertaut ke transaksi asal.
- Admin mencatat modal awal, tambahan, dan penarikan; saldo modal berjalan = modal awal + tambahan - penarikan. Modal tidak boleh dicampur dengan pendapatan atau beban usaha.
- Input pengeluaran oleh Kasir wajib menyertakan lampiran bukti lokal sebelum dapat dikirim ke Admin. Lampiran harus ikut backup/restore.
- Laporan penerimaan, tagihan, arus kas, modal, dan laba/rugi harus dibedakan. Kebijakan pengakuan HPP/biaya langsung dan persediaan/aset perlu diselesaikan konsisten sebelum implementasi laporan final.

### Alokasi dana dan kendali penggunaan Kasir
- Setiap penerimaan dicatat langsung. Admin mengalokasikan dana berdasarkan tujuan, nominal/batas, sumber, periode, dan petugas.
- Kasir hanya dapat menggunakan dana yang sudah dialokasikan dan disetujui Admin; sistem mencegah penggunaan tanpa alokasi aktif atau melebihi sisa alokasi.
- Sistem melacak nilai alokasi, realisasi, dan sisa. Setiap realisasi wajib memiliki bukti dan diajukan untuk pemeriksaan Admin.
- Persetujuan alokasi tidak sama dengan pengesahan pengeluaran. Admin tetap menyetujui/menolak bukti realisasi dengan alasan dan audit trail.
- Perubahan alokasi dan koreksi realisasi harus tercatat; hak akses ditegakkan di domain/use case.


## Keputusan tambahan lintas-tahap
- Tarif grooming, tarif penitipan VIP/Normal, sumber dana alokasi Kasir, serta kebijakan DP hangus/pembatalan/penalti adalah konfigurasi dinamis yang dapat diubah Admin kapan saja. Perubahan tidak boleh mengubah transaksi/reservasi historis; simpan snapshot konfigurasi.
- QRIS: Admin mengunggah gambar QRIS yang disimpan lokal; Kasir dapat menampilkannya offline. Pembayaran hanya dicatat setelah konfirmasi, bukan hanya karena gambar QRIS telah ditampilkan.
- Autentikasi lokal menggunakan ID dan password; password harus di-hash dengan aman. Rancangan penguncian akun dan pemulihan Admin diselesaikan sebelum implementasi autentikasi.
- Laporan harian, bulanan, dan tahunan dapat diekspor ke PDF secara offline; akses ekspor laporan keuangan lengkap hanya untuk Admin.
- Pengujian printer Bluetooth 58/80 mm ditunda ke tahap uji perangkat. Acceptance testing transaksi gabungan, pembayaran parsial, refund, dan pemulihan data ditunda ke tahap pengujian akhir dan wajib lulus sebelum rilis.

## Keputusan bisnis terbaru — upah pekerja, persediaan, laporan, dan pengujian

### Upah pekerja dan biaya operasional pekerja
- Setiap pekerja memiliki identitas unik berupa `employee_id`; catatan upah harus dapat ditelusuri ke pekerja tersebut.
- Sistem menghitung dan mencatat upah pada tingkat transaksi dalam tabel/ledger upah pekerja. Setiap catatan mengacu pada transaksi sumber dan menyimpan rincian komponen, bukan hanya angka total harian.
- Komponen perhitungan yang dipisahkan adalah HPP grooming, HPP penitipan, ongkos antar-jemput, dan gaji harian (jika ada). HPP grooming dan HPP penitipan mengikuti aturan serta snapshot HPP pada transaksi terkait.
- Ongkos antar-jemput dan gaji harian dicatat Admin sebagai biaya operasional harian, ditampilkan dalam laporan, dan ditautkan/diakomodasi dalam catatan upah pekerja. Sistem harus menjaga keterlacakan agar satu biaya tidak dihitung ganda.
- Pekerja dapat mengambil dana upah kapan saja sesuai kebutuhan. Setiap pengambilan dicatat sebagai entri pembayaran/pengambilan upah tersendiri, berisi employee_id, tanggal/waktu, nominal, metode, pencatat, dan referensi. Pengambilan mengurangi saldo upah tersedia, bukan menghapus perhitungan upah.
- Laporan upah dapat direkap harian, mingguan, dan bulanan serta menampilkan upah dihitung, pengambilan/pembayaran, dan saldo yang masih tersedia.
- Upah per transaksi harus tetap dapat ditelusuri ke transaksi dan laporan transaksi sumber. Jangan membuat pembagian otomatis biaya harian ke pekerja atau kucing tanpa aturan pembagian yang disetujui.

### HPP dan laporan laba-rugi
- HPP grooming dihitung dari harga jasa grooming sebelum diskon; diskon tidak mengubah dasar HPP. Add-on/treatment tambahan tidak terkena HPP grooming kecuali Admin menetapkan aturan terpisah.
- HPP penitipan dihitung dari tarif penitipan x persentase HPP Admin x jumlah hari tagihan x jumlah kucing. Persentase HPP penitipan boleh 0 jika tidak ditetapkan Admin.
- Nilai HPP/biaya langsung yang masuk laporan harus berasal dari perhitungan dan snapshot transaksi serta dapat ditelusuri ke laporan/rincian transaksi sumber. Perubahan pengaturan hanya berlaku pada transaksi berikutnya.
- Komponen biaya pekerja dan pengambilan upah ditampilkan terpisah; laporan tidak boleh mencampur perhitungan upah dengan pembayaran/pengambilan aktual.

### Persediaan dan produk
- Admin mencatat barang masuk/pembelian, jumlah, harga modal, dan harga jual pada master/pencatatan persediaan.
- Kasir menjual barang melalui transaksi; sistem mencatat barang keluar dan mengurangi stok berdasarkan kuantitas yang terjual.
- Harga jual yang digunakan Kasir berasal dari harga yang ditetapkan Admin dan disimpan sebagai snapshot pada detail transaksi.
- Sistem menyimpan harga modal/biaya perolehan dan menghubungkan barang keluar/penjualan dengan transaksi sumber agar HPP barang terjual dapat ditentukan dan dilaporkan. Jangan mengarang metode valuasi stok; metode dan penyesuaian stok harus ditetapkan sebelum implementasi akuntansi persediaan final.

### Aset/peralatan
- Pembelian aset dicatat dalam daftar aset beserta nilai dan rincian pembeliannya, serta transaksi pengeluaran kas terkait.
- Pencatatan aset dan arus kas keluar harus saling tertaut. Jangan menghitung nilai pembelian yang sama dua kali sebagai beban laba-rugi; klasifikasi akuntansinya harus dibedakan dari pencatatan kas keluar.

### Login dan keamanan akun
- Akses aplikasi menggunakan sistem login lokal berbasis akun/ID pengguna dan password sesuai peran Admin/Kasir.
- Setiap aktivitas penting ditautkan ke identitas akun yang login. Password wajib disimpan sebagai hash aman.
- Penguncian akun dan pemulihan akses Admin ditangani sebagai bagian dari mekanisme login/keamanan akun; detail kebijakan percobaan gagal, durasi penguncian, dan prosedur pemulihan harus ditetapkan dalam desain autentikasi sebelum implementasi.

### Pengujian
- Pengujian transaksi gabungan, pembayaran bertahap, refund, backup/restore, dan printer fisik dilakukan selama pemrosesan kode aplikasi pada tahap implementasi/pengujian yang relevan.
- Pengujian tidak dihapus atau dianggap opsional; hasil dan bukti kelulusannya dicatat sebelum aplikasi dinyatakan siap rilis.

## Keputusan bisnis terbaru — alokasi biaya pekerja, sumber dana persediaan, dan keamanan login

### Alokasi ongkos antar-jemput dan gaji harian
- Ongkos antar-jemput dan gaji harian yang dicatat Admin sebagai biaya harian dialokasikan ke catatan upah berdasarkan transaksi yang benar-benar terjadi.
- Setiap alokasi harus memiliki referensi transaksi sumber dan dicatat pada ledger/tabel upah bersama employee_id, transaction_id, komponen biaya, nominal, tanggal/waktu, serta pencatat.
- Perhitungan HPP grooming dan HPP penitipan tetap berasal dari transaksi masing-masing sesuai snapshot HPP. Ongkos antar-jemput dan gaji harian dicatat sebagai komponen terpisah.
- Jangan membuat pembagian rata, persentase, atau nilai alokasi otomatis yang belum ditentukan. Nilai alokasi harus dapat ditelusuri ke transaksi yang menjadi dasarnya.
- Pekerja dapat mengambil upah kapan saja. Setiap pengambilan/pembayaran upah dicatat sebagai entri tersendiri dan mengurangi saldo upah tersedia tanpa menghapus catatan upah yang telah dihitung.
- Laporan upah menampilkan rincian per karyawan, per transaksi, komponen upah, total terhitung, pembayaran/pengambilan, dan saldo.

### Persediaan dan pencatatan sumber dana
- Admin mencatat barang masuk/pembelian, kuantitas, modal/harga perolehan, harga jual, dan sumber dana.
- Barang keluar karena penjualan dicatat melalui transaksi Kasir dan mengurangi stok sesuai kuantitas yang terjual.
- Jika pembelian/modal barang menggunakan uang kas, catat pengeluaran dan pengurangan kas sesuai nominal yang benar-benar dibayarkan.
- Jika modal/pembelian barang bersumber dari hasil transaksi, catat sebagai pengeluaran yang terhubung dengan sumber penerimaan/transaksi terkait.
- Simpan referensi sumber dana dan transaksi pembelian/barang masuk agar aliran dana dapat ditelusuri. Hindari mencatat pembayaran/pembelian yang sama lebih dari sekali.
- Harga modal barang menjadi dasar pencatatan biaya barang terjual; metode valuasi ketika stok memiliki beberapa harga modal berbeda harus ditentukan sebelum perhitungan HPP persediaan final diimplementasikan.

### Login, penguncian, dan pemulihan akun
- Login lokal menggunakan akun/ID pengguna dan password; password disimpan sebagai hash aman.
- Setelah 3 kali percobaan memasukkan password yang salah, akun dikunci.
- Pemulihan/pembukaan kunci akun hanya dapat dilakukan dengan izin Admin dan dikelola oleh Admin.
- Sistem mencatat percobaan gagal, penguncian, pemulihan/pembukaan kunci, waktu, akun terkait, dan Admin yang melakukan/menyetujui tindakan dalam audit log.
- Admin tetap menjadi pengelola akun dan hak akses pengguna. Jangan menyediakan jalur pemulihan yang melewati otorisasi Admin.

## Keputusan bisnis terbaru — ongkos antar-jemput dan identitas produk persediaan (2026-12-16)

### Ongkos antar-jemput dan gaji harian
- Admin mengatur secara terpisah tarif ongkos antar-jemput yang dibayar pelanggan dan HPP/upah pekerja untuk penjemputan.
- Nilai awal HPP/upah penjemputan adalah Rp15.000 dan dapat diubah Admin.
- HPP/upah Rp15.000 dihitung satu kali untuk satu kejadian penjemputan yang terkait dengan satu bill/lokasi, bukan per kucing. Jika satu bill/lokasi mencakup beberapa kucing dalam satu penjemputan, HPP/upah tetap satu kali.
- Jika layanan penjemputan digunakan, transaksi mencatat tarif yang dibebankan kepada pelanggan sebagai pendapatan dan nominal HPP/upah penjemputan sebagai biaya/upah pekerja yang tertaut ke bill/transaksi. Contoh: tarif pelanggan Rp20.000 dan HPP/upah Rp15.000 menghasilkan selisih kotor Rp5.000 sebelum biaya lain.
- Jika tidak ada layanan penjemputan, transaksi tidak mencatat pendapatan atau HPP/upah penjemputan.
- Gaji harian diinput Admin dan dicatat ke database/ledger upah karyawan berdasarkan absensi masuk kerja. Gaji harian dikaitkan dengan transaksi yang benar-benar terjadi, tetapi formula pembagian nominal gaji harian ke transaksi/karyawan belum ditetapkan. Sistem tidak boleh mengarang pembagian rata, persentase, atau formula otomatis.

### Persediaan — nama produk sama dengan ID berbeda
- Nama produk yang tampil boleh sama persis, tetapi setiap pencatatan produk dengan harga modal berbeda harus menggunakan product_id/ID produk internal yang berbeda.
- Setiap product_id memiliki harga modal, harga jual, dan jumlah stok sendiri-sendiri.
- Jika barang yang sama masuk kembali dengan harga modal berbeda, buat entri/ID produk baru dengan nama tampilan yang sama; jangan mengubah harga modal atau stok pada ID produk lama.
- Penjualan harus mengurangi stok dari product_id yang dipilih sehingga harga modal/HPP tetap mengikuti identitas produk yang dijual. Jangan menggabungkan stok antar-ID secara otomatis.
- Contoh: “Shampoo A” dengan modal Rp20.000 dan “Shampoo A” dengan modal Rp25.000 adalah dua ID produk berbeda meskipun nama tampilannya sama.
- Dengan pendekatan ini, harga modal tetap terjaga per ID produk; metode FIFO atau rata-rata tertimbang tidak diterapkan untuk menggabungkan harga modal antar-ID.

### Hal yang masih belum diputuskan
- Formula pembagian gaji harian ke transaksi dan/atau karyawan tetap menunggu keputusan pemilik. Sampai formula ditetapkan, sistem hanya menyimpan nominal gaji harian, data absensi, dan hubungan transaksi yang relevan tanpa membuat nominal alokasi otomatis.


## Addendum pembukuan dan UI awal — 2026-12-16

### Acuan pembukuan workbook
Workbook `RINCIAN LAPORAN JUNI.xlsx` telah ditemukan kembali dan dibaca sebagai acuan struktur pembukuan. Enam lembar sumber tetap dipertahankan sebagai konsep modul: ORDER GROOMING, ORDER PENITIPAN, RINCIAN KEUANGAN, HARIAN, KALENDER JADWAL, dan UPAH KERJA PENITIPAN. Workbook adalah referensi struktur historis; nilai dan rumus lama tidak otomatis menjadi tarif atau kebijakan aktif.

- **Rincian Keuangan** memisahkan pendapatan (penitipan, grooming, transport, lainnya), pengeluaran (HPP grooming, beban transport, biaya lainnya), total, debit/kredit, saldo, serta posisi tunai dan transfer bank.
- **Harian** menampilkan saldo cash awal, BON, pendapatan, HPP, pengeluaran, total setor, dan saldo cash berjalan. Saldo cash akhir suatu hari diteruskan sebagai saldo awal hari berikutnya.
- **Upah Kerja Penitipan** pada workbook historis memuat kuantitas, upah per ekor, subtotal, kasbon, total, dan uang transport. Tarif Rp5.000/ekor yang tampak pada workbook tidak boleh dijadikan tarif aktif POS baru tanpa keputusan Admin/pemilik.
- UI dan laporan POS harus menjaga pemisahan saldo kas/arus kas, pendapatan, HPP/biaya langsung, beban operasional, laba-rugi, serta saldo kekurangan upah. Jangan menyatukan semuanya menjadi satu angka saldo.

### Keputusan terbaru upah harian dan saldo kekurangan
- Gaji/upah harian setiap karyawan adalah nominal tetap per karyawan yang ditetapkan Admin, berdasarkan absensi masuk. Nominal hak upah tidak dikurangi ketika pendapatan harian tidak mencukupi.
- Sistem membandingkan dana/omzet yang tersedia sesuai kebijakan pembukuan yang disepakati dengan kewajiban upah harian. Kekurangan dicatat sebagai saldo minus berjalan dan dibawa ke hari berikutnya; surplus hari berikutnya dapat mengurangi kekurangan terdahulu.
- Saldo kekurangan ditampilkan sebagai saldo berjalan/akumulasi yang dapat ditelusuri per tanggal dan karyawan. Riwayat pembentukan dan pelunasan kekurangan tidak boleh dihapus.
- Aturan ini khusus kekurangan upah. Jangan memperluasnya otomatis ke sewa, listrik, utilitas, atau seluruh beban operasional sebelum pemilik menetapkan kebijakan tersebut.
- **Penjemputan:** HPP/upah awal Rp15.000 per kejadian penjemputan per bill/lokasi. Hanya karyawan yang benar-benar ikut menjemput yang menerima alokasi; total Rp15.000 dibagi rata di antara karyawan peserta. Jumlah kucing tidak mengubah total HPP penjemputan.
- Keputusan baru mengenai upah harian tetap menggantikan catatan lama yang menyebut formula alokasi gaji harian ke transaksi belum ditentukan. Jangan membagi gaji harian berdasarkan jumlah transaksi.

### Kerangka UI yang mulai dibangun
- Aplikasi Android native Kotlin + Jetpack Compose, offline-only, dengan database lokal Room/SQLite; UI dipisahkan dari domain/use case dan repository agar mudah diuji dan dikembangkan.
- Kerangka layar awal: Login; Beranda/Dashboard; Transaksi Baru (customer, kucing, item gabungan, pembayaran); Daftar/Riwayat Transaksi; Customer & Kucing; Penitipan/Kalender; Produk & Stok; Upah & Absensi; Pengeluaran; Laporan; Pengaturan Admin.
- Navigasi dan menu harus mengikuti peran Admin/Kasir. Kasir tidak boleh melihat fungsi laporan keuangan administratif, pengaturan, backup/restore, atau persetujuan Admin.
- Tahap UI pertama menggunakan data contoh lokal/in-memory hanya untuk memvalidasi tata letak dan alur. Jangan menganggapnya sebagai penyimpanan transaksi nyata; integrasi Room dan aturan domain dilakukan setelah kerangka layar stabil.
- Tampilan wajib ramah layar Android kecil, mendukung scroll, state kosong/loading/error, dan tidak mengandalkan internet. Printer tidak boleh menjadi syarat penyimpanan transaksi.
