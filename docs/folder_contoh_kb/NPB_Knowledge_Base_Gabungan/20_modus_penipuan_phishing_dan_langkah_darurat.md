# Modus Penipuan, Phishing, Social Engineering, dan Langkah Darurat — Nusantara Prima Bank (NPB)

Dokumen ini merupakan panduan edukasi keamanan nasabah Nusantara Prima Bank (NPB) untuk mengenali berbagai modus penipuan perbankan digital serta langkah darurat yang wajib dilakukan apabila nasabah mencurigai telah menjadi korban phishing atau rekayasa sosial (social engineering). Informasi ini merupakan bagian dari simulasi layanan keamanan NPB.

## 1. Modus Penipuan Perbankan yang Sering Terjadi

### 1.1 Pengiriman File Berbahaya (.APK)
- Pelaku mengirim pesan melalui WhatsApp/SMS berisi file berekstensi **.apk** dengan penyamaran seperti **undangan pernikahan digital**, **resi paket kurir**, **surat tilang elektronik**, **tagihan pajak**, atau **pengumuman perubahan tarif transfer bank**.
- Jika file `.apk` tersebut diinstal, malware akan mencuri SMS kode OTP dan mengambil alih akses perbankan dari jarak jauh.
- **Pencegahan**: Jangan pernah mengunduh atau menginstal file `.apk` dari chat atau sumber di luar toko aplikasi resmi (Google Play Store / Apple App Store).

### 1.2 Penelepon Palsu Mengaku Petugas NPB, BI, atau OJK
- Pelaku menghubungi melalui nomor ponsel pribadi atau nomor yang dimanipulasi, mengaku sebagai petugas NPB yang mengabarkan **kenaikan biaya transfer bulanan menjadi Rp150.000**, **pemblokiran rekening mendadak**, atau **undian berhadiah**, lalu meminta nasabah mengisi formulir tautan palsu atau menyebutkan kode OTP.
- **Fakta Resmi NPB**: Call Center resmi NPB hanyalah **1500-728** dan email resmi hanya **layanan@npb-bank.example**. NPB **tidak pernah** mengubah tarif sepihak lewat tautan chat WhatsApp dan **tidak pernah** meminta PIN, Password, OTP, maupun kode CVV kartu.

### 1.3 Situs Phishing dan Iklan Palsu di Mesin Pencari
- Pelaku membuat situs tiruan yang sangat mirip dengan halaman login NPB Online atau akun media sosial palsu dengan nama mirip NPB untuk memancing nasabah memasukkan User ID, Password, dan nomor kartu.
- **Pencegahan**: Pastikan alamat situs resmi hanya **https://npb-bank.example**. Jangan pernah memasukkan data login pada tautan yang dikirim melalui SMS, DM media sosial, atau komentar publik.

### 1.4 Penipuan QRIS Palsu dan Bukti Transfer Editan
- Penempelan stiker QRIS palsu menimpa QRIS resmi milik merchant atau kotak amal. Selalu periksa kesesuaian **nama merchant** di layar konfirmasi NPB Mobile sebelum memasukkan PIN.
- Untuk penjual/merchant, jangan hanya percaya tangkapan layar bukti transfer dari pembeli; pastikan dana benar-benar masuk melalui **mutasi rekening** di NPB Mobile atau notifikasi resmi aplikasi.

## 2. Daftar Periksa Darurat 5 Menit Pertama Jika Terlanjur Terkena Modus

Apabila Anda merasa sudah terlanjur mengklik tautan mencurigakan, menginstal file `.apk`, membagikan kode OTP, atau melihat transaksi keluar yang tidak Anda lakukan, segera lakukan langkah berikut secara berurutan:

1. **Putuskan Koneksi Internet Ponsel (khusus kasus instal file .APK)**: Segera aktifkan **Mode Pesawat (Airplane Mode)** atau matikan Wi-Fi dan data seluler agar pelaku tidak lagi dapat mengendalikan ponsel dari jarak jauh.
2. **Blokir Kartu dan Akses Mobile Banking**:
   - Gunakan perangkat lain yang aman atau hubungi segera **Call Center NPB 1500-728** (layanan darurat 24 jam) untuk meminta **pemblokiran sementara/permanen rekening, kartu debit/kredit, dan akun NPB Mobile/NPB Online**.
   - Jika Anda masih dapat mengakses NPB Mobile di perangkat yang bersih, segera ubah **Password**, **PIN Transaksi**, dan aktifkan **Blokir Kartu** di menu Kelola Kartu.
3. **Kumpulkan dan Simpan Seluruh Bukti**:
   - Ambil tangkapan layar (screenshot) riwayat percakapan pelaku, nomor telepon/WhatsApp pelaku, tautan situs palsu, nomor rekening tujuan transfer pelaku, waktu kejadian, serta nominal transaksi yang terjadi.
4. **Laporkan ke Kepolisian**:
   - Buat **Surat Tanda Penerimaan Laporan (STPL)** resmi di kantor kepolisian terdekat untuk mendukung proses investigasi dan permintaan penelusuran/pemblokiran rekening tujuan sesuai ketentuan hukum yang berlaku.
5. **Ajukan Pengaduan Resmi ke NPB**:
   - Sampaikan laporan resmi melalui Portal Pengaduan Nasabah NPB, Call Center **1500-728**, email **layanan@npb-bank.example**, atau kantor cabang NPB terdekat dengan melampirkan kronologi dan bukti pendukung.

## 3. Penanganan Investigasi dan Ketentuan Pengembalian Dana

- Setelah pengaduan resmi tercatat, nasabah menerima **nomor tiket pengaduan** untuk memantau perkembangan status penanganan.
- Estimasi waktu investigasi (SLA simulasi): **15 hari kerja** untuk sengketa kartu/transaksi tidak dikenal, dan **maksimal 20 hari kerja** untuk kasus kompleks yang melibatkan koordinasi dengan bank lain, penyedia jaringan, atau aparat penegak hukum.
- **Transparansi Keputusan**: Keputusan mengenai ada tidaknya pengembalian dana (refund) bergantung sepenuhnya pada hasil investigasi menyeluruh terhadap kronologi, log sistem, dan ketentuan hukum yang berlaku. NPB tidak dapat menjanjikan pengembalian dana otomatis, terutama apabila transaksi terverifikasi menggunakan kredensial rahasia (PIN/Password/OTP) yang dibagikan nasabah kepada pihak lain.
- Untuk memulihkan ponsel yang sempat terinfeksi file `.apk`, lakukan **Factory Reset (reset pabrik)** setelah mencadangkan foto/dokumen penting secara aman sebelum kembali menginstal aplikasi perbankan.

## 4. Prinsip Emas Keamanan Nasabah NPB

- **Jaga Kerahasiaan 4 Data Kunci**: Jangan pernah membagikan **PIN**, **Password**, **Kode OTP**, dan **3 digit CVV/CVC** kartu kepada siapa pun, termasuk pihak yang mengaku staf bank.
- **Aktifkan Notifikasi Transaksi**: Nyalakan notifikasi push NPB Mobile dan email untuk setiap transaksi keluar agar aktivitas tidak dikenal dapat terdeteksi dalam hitungan detik.
- **Periksa Kanal Resmi**: Pastikan Anda hanya berinteraksi melalui **1500-728**, **layanan@npb-bank.example**, situs **https://npb-bank.example**, dan aplikasi resmi **NPB Mobile**.
