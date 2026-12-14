# Panduan NPB Online (Internet Banking) dan Aktivasi Soft Token — Nusantara Prima Bank (NPB)

Dokumen ini menjelaskan layanan internet banking **NPB Online**, cara registrasi, penggunaan **Soft Token / m-Token**, limit transaksi harian, perpindahan perangkat baru, serta perbedaan utamanya dibandingkan aplikasi **NPB Mobile**. Seluruh ketentuan berikut merupakan data simulasi operasional Nusantara Prima Bank (NPB).

## 1. Mengenal NPB Online

**NPB Online** adalah layanan perbankan berbasis peramban web (browser) resmi Nusantara Prima Bank yang diakses melalui alamat **https://npb-bank.example**. Layanan ini dirancang untuk nasabah yang membutuhkan layar kerja lebih luas untuk transaksi nominal besar, unduh mutasi dan e-Statement bulanan, serta pengelolaan pembayaran berkala melalui komputer/laptop.

### 1.1 Perbandingan NPB Mobile vs NPB Online
| Fitur | NPB Mobile (Aplikasi Ponsel) | NPB Online (Browser Web) |
| :--- | :--- | :--- |
| **Akses** | Aplikasi Android / iOS resmi | Browser di https://npb-bank.example |
| **Limit Transfer Harian** | Hingga Rp50.000.000 (BI-FAST / Online) atau Rp100.000.000 (Sesama NPB) | Hingga **Rp100.000.000 per hari** |
| **Otorisasi Transaksi** | PIN Transaksi & Biometrik / OTP | Password Login + **Soft Token (m-Token)** / OTP |
| **Tarik Tunai Tanpa Kartu & QRIS** | Tersedia | Tidak tersedia (khusus aplikasi ponsel) |
| **Unduh e-Statement & Mutasi CSV/PDF** | Tersedia (e-Statement PDF) | Tersedia (e-Statement PDF & ekspor mutasi CSV) |
| **Pembayaran Tagihan & Transfer Terjadwal** | Tersedia | Tersedia (mendukung jadwal berulang multi-penerima) |

## 2. Registrasi dan Aktivasi NPB Online

### 2.1 Syarat Registrasi
- Memiliki rekening tabungan NPB aktif (NPB SimPel Plus, NPB Prima, atau NPB DanaKu).
- Memiliki nomor ponsel dan email aktif yang sudah terdaftar di sistem NPB.
- Sudah mengaktifkan aplikasi **NPB Mobile** (disarankan untuk aktivasi Soft Token) atau memiliki kartu debit NPB aktif.

### 2.2 Langkah Registrasi
1. Buka situs resmi **https://npb-bank.example** dan pastikan ikon gembok HTTPS aktif di bilah alamat browser.
2. Pilih menu **NPB Online > Daftar Pengguna Baru**.
3. Masukkan nomor rekening atau 16 digit nomor kartu debit NPB beserta tanggal lahir dan nomor ponsel terdaftar.
4. Masukkan kode OTP yang dikirim melalui SMS/email resmi NPB.
5. Buat **User ID** (6–20 karakter alfanumerik) dan **Password** (minimal 8 karakter kombinasi huruf besar, huruf kecil, angka, dan simbol).
6. Setelah registrasi berhasil, aktifkan **Soft Token (m-Token)** untuk dapat menjalankan transaksi finansial.

## 3. Penggunaan Soft Token (m-Token)

**Soft Token (m-Token)** adalah fitur penghasil kode otorisasi dinamis 6 digit (Challenge-Response / TOTP) yang terintegrasi di dalam menu **Keamanan > Soft Token** pada aplikasi **NPB Mobile**.

### 3.1 Mengapa Menggunakan Soft Token?
- Lebih aman daripada SMS OTP karena terikat secara kriptografis ke perangkat terdaftar nasabah.
- Tetap dapat digunakan saat berada di luar negeri tanpa bergantung pada sinyal SMS roaming (selama koneksi internet/Wi-Fi tersedia atau mode offline TOTP sinkron).
- Wajib digunakan untuk transaksi finansial bernilai besar di NPB Online dan penambahan daftar rekening tujuan baru.

### 3.2 Cara Aktivasi Soft Token
1. Masuk ke aplikasi **NPB Mobile** pada ponsel utama Anda.
2. Pilih menu **Profil & Keamanan > Aktivasi Soft Token**.
3. Masukkan **PIN Transaksi NPB Mobile** dan verifikasi kode aktivasi yang dikirim ke nomor ponsel terdaftar.
4. Buat **PIN Soft Token (6 digit)** yang berbeda dari PIN ATM maupun PIN login.
5. Setelah aktif, setiap kali melakukan transaksi finansial di NPB Online, buka menu **Soft Token** di NPB Mobile untuk mendapatkan kode respons 6 digit (berlaku 60 detik) dan masukkan pada halaman konfirmasi NPB Online.

## 4. Perpindahan ke Ponsel / Perangkat Baru

Demi mencegah pembajakan akun, NPB menerapkan kebijakan **satu perangkat utama aktif** untuk NPB Mobile dan Soft Token:
1. Jika mengganti ponsel, pasang aplikasi **NPB Mobile** resmi di ponsel baru dan login dengan User ID serta Password Anda.
2. Sistem akan mendeteksi perangkat baru dan meminta verifikasi **OTP ke nomor ponsel terdaftar**, **verifikasi e-KTP/biometrik wajah**, serta **PIN Transaksi**.
3. Setelah perangkat baru terverifikasi, sesi dan Soft Token di perangkat lama otomatis dinonaktifkan.
4. Untuk alasan keamanan, transaksi transfer nominal besar pada perangkat baru dapat dikenai masa tunggu (cooling-off period) selama **12 jam** sejak aktivasi perangkat baru.
5. Jika nomor ponsel lama sudah hilang atau tidak aktif, pembaruan nomor ponsel wajib dilakukan di **kantor cabang NPB** dengan membawa e-KTP asli.

## 5. Kendala Login, Akun Terblokir, dan Keamanan Sesi

- **Batas Salah Password / Token**: Salah memasukkan Password NPB Online atau PIN Soft Token sebanyak **3 kali berturut-turut** akan mengunci akses sementara demi keamanan.
- **Cara Reset Password / Buka Blokir**: Gunakan menu **Lupa Password** di halaman login NPB Online (memerlukan verifikasi data kartu/rekening dan OTP) atau hubungi Call Center NPB **1500-728** (24 jam) untuk bantuan pembukaan blokir setelah verifikasi identitas.
- **Auto-Logout (Session Timeout)**: Demi melindungi data Anda, sesi NPB Online akan keluar secara otomatis apabila tidak ada aktivitas selama **10 menit**.
- **Tips Keamanan Browser**: Selalu ketik alamat **https://npb-bank.example** secara manual (jangan klik tautan dari pesan singkat atau iklan mesin pencari), hindari login di komputer publik/warnet, dan selalu klik tombol **Keluar (Logout)** setelah selesai bertransaksi.

## 6. Pertanyaan yang Sering Diajukan (FAQ)

**Apakah NPB Online dikenai biaya bulanan?**
Tidak. Layanan NPB Online dan aktivasi Soft Token tidak dikenai biaya bulanan (Rp0). Biaya transaksi (seperti BI-FAST Rp2.500 atau RTGS Rp25.000) mengikuti tarif resmi transaksi NPB.

**Mengapa kode Soft Token selalu ditolak saat dimasukkan di NPB Online?**
Pastikan pengaturan tanggal dan waktu pada ponsel Anda disetel ke **Otomatis (Network-provided time)** karena selisih jam perangkat membuat kode TOTP tidak cocok. Selain itu, pastikan kode dimasukkan sebelum masa berlaku 60 detik habis.

**Apakah saya bisa mengakses NPB Online tanpa mengaktifkan Soft Token?**
Anda tetap dapat masuk untuk melihat saldo, mutasi rekening, dan mengunduh e-Statement (akses non-finansial). Namun, untuk transaksi finansial seperti transfer dan pembayaran tagihan, aktivasi Soft Token atau verifikasi OTP tetap diperlukan.

**Peringatan Keamanan:** Petugas NPB tidak pernah meminta User ID, Password, PIN Soft Token, maupun kode OTP Anda. Jika melihat aktivitas mencurigakan di NPB Online, segera hubungi **1500-728** (24 jam) atau email **layanan@npb-bank.example**.
