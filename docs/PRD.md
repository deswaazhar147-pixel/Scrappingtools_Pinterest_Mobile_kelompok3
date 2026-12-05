# \[NAMA TOOLS\] — Tools Scraping Mobile Pinterest & Dashboard Berlogin

| Atribut Dokumen | Keterangan |
| :--- | :--- |
| **Nama Proyek** | \[NAMA TOOLS\] |
| **Kelompok** | Kelompok 3 (Desmiwa Azhar, Zahrul Riskya Rahmandira, Justicia Nadien Azzahra, Siska Ayu Ramadhani) |
| **Target Platform** | Aplikasi Mobile Pinterest (Perangkat Android Fisik via USB) & Web Dashboard Lokal |
| **Status Dokumen** | Acuan Tunggal Implementasi (Pra-Pengkodean) |
| **Tanggal Dokumen** | 23 November 2026 |
| **Tenggat Pengumpulan** | 7 Desember 2026, pukul 23:00 WIB |

## 1. Ringkasan dan Latar Belakang

**\[NAMA TOOLS\]** adalah perangkat lunak berbasis Python yang dirancang untuk melakukan ekstraksi data (*scraping*) secara otomatis dari aplikasi mobile **Pinterest** pada perangkat Android fisik yang terhubung melalui kabel USB, kemudian menyajikan data hasil ekstraksi tersebut pada sebuah dashboard web yang dilindungi sistem login.

Proyek ini dikembangkan untuk memenuhi tugas mata kuliah dengan ketentuan utama bahwa pengambilan data dari aplikasi mobile memiliki bobot nilai dasar 95, seluruh data berhasil disimpan dan ditampilkan pada dashboard berlogin, serta seluruh anggota tim berkontribusi aktif dalam penulisan kode di repositori GitHub.

Saat ini folder proyek masih berada pada kondisi awal (kosong) dan belum memiliki implementasi kode maupun keputusan teknis final. Dokumen `README.md` ini berfungsi sebagai *Product Requirements Document* (PRD) sekaligus acuan tunggal bagi tim sebelum memulai eksperimen kelayakan (*Phase 0*) dan penulisan kode. Mengingat akun Pinterest diasumsikan sudah dalam keadaan login secara manual di perangkat Android pengujian, fokus pengembangan diarahkan pada otomasi pembacaan antarmuka aplikasi secara aman dan terukur.

## 2. Tujuan dan Indikator Keberhasilan

Tujuan proyek ini adalah membangun alur kerja *end-to-end* yang mampu mengekstrak metadata pin beserta komentar publik dari aplikasi mobile Pinterest menggunakan Python dan menampilkannya secara terstruktur pada dashboard web berlogin.

| No. | Tujuan | Indikator Keberhasilan Terukur |
| :--- | :--- | :--- |
| 1 | Otomasi ekstraksi data aplikasi mobile Pinterest | Skrip Python mampu mengendalikan aplikasi Pinterest di HP Android asli via USB dan mengumpulkan minimal **50 pin unik** beserta komentar yang tersedia untuk kata kunci `[KEYWORD/TOPIK SCRAPING]`. |
| 2 | Konsistensi struktur dan integritas data | Minimal **95% data pin** tersimpan rapi ke penyimpanan lokal tanpa menyebabkan aplikasi *crash*, dengan setiap atribut yang tidak tersedia di antarmuka diisi nilai `null`. |
| 3 | Penyajian data melalui dashboard berlogin | Dashboard dapat dijalankan secara lokal, memblokir akses tanpa sesi login yang sah, dan menampilkan **100% data** pin serta komentar dari penyimpanan lokal. |
| 4 | Kepatuhan ketentuan tugas dan kolaborasi tim | Seluruh kode sumber terunggah di GitHub dengan **100% anggota** (Desmiwa Azhar, Zahrul Riskya Rahmandira, Justicia Nadien Azzahra, Siska Ayu Ramadhani) memiliki kontribusi *commit* kode, disertai dokumentasi dan arsip `kelompok3_TugasKelompok.zip` sebelum **7 Desember 2026, pukul 23:00 WIB**. |

## 3. Ruang Lingkup (In-Scope) dan Non-Goals

### 3.1 Ruang Lingkup (In-Scope)

* Otomasi interaksi antarmuka aplikasi mobile Pinterest di perangkat Android asli melalui koneksi USB menggunakan Python (pencarian kata kunci `[KEYWORD/TOPIK SCRAPING]`, pengguliran layar, pembukaan detail pin, dan pembukaan panel komentar).
* Ekstraksi metadata utama pin dan daftar komentar publik yang tampil di layar aplikasi.
* Penyimpanan hasil ekstraksi ke basis data lokal terstruktur yang terhubung langsung dengan dashboard.
* Pembuatan dashboard web lokal berfitur autentikasi (login dan logout), ringkasan statistik, tabel daftar pin, tampilan detail komentar, serta pencarian dan penyaringan data.
* Penyusunan dokumentasi akhir proyek, pengelolaan repositori GitHub kelompok, dan pengemasan file `kelompok3_TugasKelompok.zip` setelah fitur inti selesai.

### 3.2 Di Luar Ruang Lingkup (Non-Goals)

* Otomasi pendaftaran akun atau proses login otomatis ke dalam aplikasi Pinterest (akun sudah login manual di perangkat Android sebelum skrip dijalankan).
* Pengunduhan file gambar atau video mentah ke penyimpanan lokal; sistem hanya mencatat tautan URL pin apabila tersedia.
* Aksi perubahan status pada akun Pinterest, seperti menyukai pin, menyimpan pin ke *board*, mengikuti pengguna lain, atau mengirim komentar.
* Teknik intrusif seperti *rooting* perangkat Android, modifikasi paket aplikasi (APK), atau upaya menembus proteksi keamanan aplikasi.
* Hosting dashboard ke server publik komersial; dashboard dirancang untuk dijalankan pada lingkungan lokal saat demonstrasi dan penilaian.

## 4. Pengguna dan Use Case

| Peran Pengguna | Deskripsi | Use Case Utama |
| :--- | :--- | :--- |
| **Mahasiswa (Anggota Kelompok 3)** | Pengembang dan operator tools scraping maupun dashboard. | Menjalankan skrip scraper via USB untuk mengumpulkan data topik `[KEYWORD/TOPIK SCRAPING]`, memverifikasi kelengkapan data di dashboard, melakukan pencarian/filter data, serta menyiapkan dokumentasi dan repositori GitHub. |
| **Dosen Penilai** | Evaluator hasil tugas akhir mata kuliah. | Melakukan login ke dashboard menggunakan kredensial demo yang disediakan, memeriksa kelengkapan data hasil scraping mobile Pinterest, memverifikasi fitur dashboard, serta memeriksa dokumentasi dan riwayat kontribusi kode tiap anggota di GitHub. |

## 5. Functional Requirements

### 5.1 Modul Scraper (Python + Android USB)

| ID | Kebutuhan Fungsional | Prioritas |
| :--- | :--- | :--- |
| **FR-01** | Sistem mampu mendeteksi dan memvalidasi koneksi perangkat Android fisik yang terhubung melalui USB (ADB) sebelum proses scraping dimulai. | **Must** |
| **FR-02** | Sistem mampu membuka atau berinteraksi dengan aplikasi mobile Pinterest yang sudah dalam keadaan login manual di perangkat Android `[asumsi, verifikasi di Phase 0]`. | **Must** |
| **FR-03** | Sistem mampu menavigasi ke fitur pencarian aplikasi Pinterest dan memasukkan kata kunci `[KEYWORD/TOPIK SCRAPING]`. | **Must** |
| **FR-04** | Sistem mampu menggulir (*scroll*) halaman hasil pencarian secara bertahap untuk mengumpulkan daftar pin unik hingga mencapai batas kuota per sesi. | **Must** |
| **FR-05** | Sistem mampu membuka halaman detail setiap pin dan mengekstrak atribut metadata utama pin yang tampil di antarmuka aplikasi. | **Must** |
| **FR-06** | Sistem mampu membuka bagian komentar pada halaman detail pin dan mengekstrak daftar komentar publik yang tampil di layar. | **Must** |
| **FR-07** | Sistem wajib mengisi nilai `null` secara eksplisit pada setiap field yang tidak tersedia di antarmuka serta mencegah penyimpanan data pin duplikat. | **Must** |
| **FR-08** | Sistem mampu menyimpan seluruh data pin dan komentar hasil ekstraksi ke penyimpanan data lokal terstruktur yang dibaca oleh dashboard. | **Must** |
| **FR-09** | Sistem mampu melewati pin yang sudah tersimpan sebelumnya (*deduplication check*) saat skrip dijalankan ulang untuk topik yang sama. | **Should** |
| **FR-10** | Sistem menyediakan opsi ekspor hasil scraping ke berkas CSV atau JSON melalui perintah terminal (CLI). | **Could** |

### 5.2 Modul Dashboard Web Berlogin

| ID | Kebutuhan Fungsional | Prioritas |
| :--- | :--- | :--- |
| **FR-11** | Dashboard menyediakan halaman login yang memvalidasi username dan password pengguna sebelum membuka akses ke data. | **Must** |
| **FR-12** | Dashboard menerapkan proteksi sesi pada seluruh rute halaman internal sehingga pengguna yang belum login otomatis diarahkan ke halaman login, serta menyediakan tombol logout. | **Must** |
| **FR-13** | Dashboard menampilkan ringkasan statistik utama berupa jumlah total pin, jumlah total komentar, dan informasi waktu scraping terakhir. | **Must** |
| **FR-14** | Dashboard menampilkan daftar seluruh pin hasil scraping dalam bentuk tabel yang informatif, termasuk menampilkan penanda kosong yang rapi untuk field bernilai `null`. | **Must** |
| **FR-15** | Dashboard menyediakan tampilan detail untuk setiap pin guna menampilkan seluruh daftar komentar yang terhubung dengan pin tersebut. | **Must** |
| **FR-16** | Dashboard menyediakan fitur pencarian teks dan filter data berdasarkan judul, deskripsi, atau username pembuat pin. | **Should** |
| **FR-17** | Dashboard menyediakan tombol untuk mengunduh dataset hasil scraping dalam format CSV atau JSON. | **Could** |

### 5.3 Tahap Akhir: Dokumentasi, ZIP, dan GitHub

| ID | Kebutuhan Fungsional | Prioritas |
| :--- | :--- | :--- |
| **FR-18** | Tim menyusun dokumentasi lengkap proyek (latar belakang, tujuan, panduan instalasi, panduan penggunaan, dan penjelasan alur kode) setelah fitur inti selesai. | **Must** |
| **FR-19** | Seluruh kode sumber dan sampel data tersimpan di repositori GitHub kelompok dengan bukti *commit* kode dari setiap anggota (Desmiwa Azhar, Zahrul Riskya Rahmandira, Justicia Nadien Azzahra, Siska Ayu Ramadhani). | **Must** |
| **FR-20** | Seluruh file proyek dan dokumentasi dikemas ke dalam arsip `kelompok3_TugasKelompok.zip` sebelum tenggat pengumpulan. | **Must** |

## 6. Skema Data

Data hasil scraping disimpan dalam dua entitas relasional (`pins` dan `comments`). Setiap atribut yang tidak ditemukan atau tidak ditampilkan pada antarmuka aplikasi Pinterest wajib disimpan dengan nilai `null`.

### 6.1 Tabel Data Pin (`pins`)

| Nama Field | Tipe Data | Deskripsi | Status Ketersediaan di UI Pinterest |
| :--- | :--- | :--- | :--- |
| `pin_id` | String (PK) | Identifier unik pin (diambil dari URL pin jika ada, atau hash internal hasil ekstraksi). | belum diketahui, verifikasi di Phase 0 |
| `pin_url` | String / Null | Tautan langsung menuju halaman pin (misalnya melalui alur Bagikan dan Salin Tautan). | belum diketahui, verifikasi di Phase 0 |
| `keyword` | String | Kata kunci pencarian `[KEYWORD/TOPIK SCRAPING]` yang digunakan saat scraping. | tersedia (dari input skrip) |
| `judul` | String / Null | Judul utama pin yang tampil di halaman detail pin. | kemungkinan tersedia di UI |
| `deskripsi` | String / Null | Teks deskripsi atau keterangan tambahan pada pin. | kemungkinan tersedia di UI |
| `username` | String / Null | Nama tampilan atau username akun pembuat/pengunggah pin. | kemungkinan tersedia di UI |
| `user_id` | String / Null | ID numerik atau identifier internal akun pembuat pin. | belum diketahui, verifikasi di Phase 0 |
| `board` | String / Null | Nama *board* tempat pin tersebut disimpan. | belum diketahui, verifikasi di Phase 0 |
| `tanggal` | String / Null | Tanggal unggah atau waktu publikasi pin. | belum diketahui, verifikasi di Phase 0 |
| `reaksi` | String / Null | Jumlah reaksi/suka (*likes/reactions*) yang tampil pada pin. | kemungkinan tersedia di UI |
| `jumlah_komentar` | Integer / Null | Total komentar yang tercatat pada tampilan pin. | kemungkinan tersedia di UI |
| `scraped_at` | DateTime | Waktu (timestamp) saat data pin berhasil diekstrak oleh skrip. | tersedia (dari sistem lokal) |

### 6.2 Tabel Data Komentar (`comments`)

| Nama Field | Tipe Data | Deskripsi | Status Ketersediaan di UI Pinterest |
| :--- | :--- | :--- | :--- |
| `comment_id` | String (PK) | Identifier unik komentar (dibuat secara deterministik dari kombinasi `pin_id`, `comment_username`, dan `isi_komentar`). | tersedia (dibangkitkan skrip) |
| `pin_id` | String (FK) | Referensi ke `pin_id` pada tabel `pins`. | tersedia (relasi internal) |
| `comment_username` | String / Null | Nama akun pengguna yang menulis komentar. | kemungkinan tersedia di UI |
| `comment_user_id` | String / Null | ID internal pengguna yang menulis komentar. | belum diketahui, verifikasi di Phase 0 |
| `isi_komentar` | String / Null | Teks lengkap isi komentar yang tampil pada daftar komentar. | kemungkinan tersedia di UI |
| `waktu_komentar` | String / Null | Keterangan waktu relatif atau tanggal komentar dipublikasikan (misalnya "2h" atau "3 hari lalu"). | kemungkinan tersedia di UI |
| `scraped_at` | DateTime | Waktu (timestamp) saat komentar berhasil diekstrak oleh skrip. | tersedia (dari sistem lokal) |

## 7. Pendekatan Teknis

### 7.1 Perbandingan Opsi Pendekatan

| Aspek Penilaian | Opsi A: UI Automation (Python + ADB + `uiautomator2`) | Opsi B: Intersepsi Trafik Jaringan (Proxy HTTP/HTTPS) |
| :--- | :--- | :--- |
| **Cara Kerja** | Mengendalikan layar perangkat Android fisik via USB dan membaca pohon hierarki elemen antarmuka (XML/Accessibility nodes) aplikasi Pinterest secara langsung. | Merekam paket permintaan dan respons jaringan antara aplikasi Pinterest dan server melalui proxy lokal. |
| **Kelebihan** | Memanfaatkan sesi akun Pinterest yang sudah login manual di HP; perilaku identik dengan pengguna manusia; tidak memerlukan modifikasi aplikasi. | Ekstraksi data terstruktur bisa lebih cepat apabila payload respons terbaca jelas. |
| **Kekurangan** | Kecepatan ekstraksi bergantung pada animasi layar dan waktu muat UI; atribut tersembunyi di balik layar (seperti `user_id` internal) mungkin tidak tampil di UI. | Aplikasi mobile modern umumnya menerapkan *certificate pinning* sehingga isi trafik terenkripsi tidak dapat dibaca oleh proxy standar. |
| **Risiko** | Perubahan struktur tampilan/ID elemen akibat pembaruan versi aplikasi Pinterest dapat memengaruhi selektor skrip. | Terhalang oleh proteksi jaringan aplikasi sehingga berisiko gagal total memperoleh data tanpa melanggar batasan proyek. |

### 7.2 Rekomendasi Pilihan Awal dan Alasan

Tim merekomendasikan **Opsi A: UI Automation menggunakan Python, ADB, dan `uiautomator2`** sebagai pendekatan utama. Alasan pemilihan ini adalah:

1. Akun Pinterest sudah dalam kondisi login manual pada perangkat Android fisik sehingga skrip dapat langsung beroperasi pada sesi sah tanpa perlu menangani alur autentikasi.
2. Pendekatan ini membaca langsung teks yang tampil di layar sehingga tidak terhalang oleh pembatasan *certificate pinning* pada lapisan jaringan.
3. Seluruh proses berjalan pada perangkat Android asli tanpa *rooting* maupun modifikasi aplikasi.

### 7.3 Rencana Fallback

* **Fallback Selektor UI:** Jika atribut `resource-id` elemen tidak tersedia atau dinamis `[asumsi, verifikasi di Phase 0]`, skrip beralih menggunakan kombinasi pencarian berbasis `text`, `content-desc`, atau posisi hierarki relatif elemen.
* **Fallback Ekstraksi URL Pin:** Jika tautan pin tidak tampil langsung sebagai teks di layar, skrip menggunakan alur klik tombol *Bagikan (Share)* lalu *Salin Tautan (Copy Link)* dan membaca isi *clipboard* perangkat Android `[asumsi, verifikasi di Phase 0]`.
* **Fallback Atribut Tersembunyi:** Jika atribut seperti `user_id`, `board`, atau `tanggal` tidak ditemukan di layar maupun *clipboard*, skrip tidak memaksakan pengambilan dan langsung menyimpannya sebagai `null` sesuai aturan skema data.

## 8. Requirement Non-Fungsional

### 8.1 Keamanan

* Kata sandi akun pengguna dashboard tidak boleh disimpan dalam bentuk teks biasa (*plaintext*); kata sandi wajib disimpan dalam bentuk *hash* kriptografis yang aman.
* Dilarang keras menyimpan kredensial login (username/password dashboard maupun akun pribadi), token sesi, atau kunci rahasia di dalam repositori GitHub. Kredensial lokal dikelola melalui berkas konfigurasi lingkungan (`.env`) yang diabaikan oleh `.gitignore`.

### 8.2 Etika Scraping

* Pengambilan data hanya menargetkan konten publik yang muncul dari hasil pencarian kata kunci `[KEYWORD/TOPIK SCRAPING]` menggunakan akun milik anggota kelompok sendiri.
* Skrip wajib menerapkan jeda acak (*random delay*) antara **2 hingga 5 detik** pada setiap aksi navigasi atau pengguliran layar untuk menghindari beban berlebih dan menyerupai kecepatan interaksi manusia.
* Skrip menerapkan pembatasan jumlah data maksimal per sesi (misalnya 50–100 pin per sesi) agar aktivitas tetap wajar.

### 8.3 Kemudahan Instalasi dan Reproduksibilitas

* Seluruh pustaka Python yang dibutuhkan dicatat lengkap dalam berkas `requirements.txt` beserta versi yang kompatibel.
* Struktur proyek dan perintah menjalankan scraper maupun dashboard dibuat sederhana sehingga dapat dijalankan ulang pada komputer penguji maupun dosen penilai dengan langkah minimal.

## 9. Asumsi, Risiko, dan Mitigasi

| Kategori | Deskripsi Asumsi / Risiko | Dampak | Strategi Mitigasi |
| :--- | :--- | :--- | :--- |
| **Asumsi Teknis** | Aplikasi Pinterest di perangkat pengujian sudah login manual, koneksi USB Debugging aktif, dan layar tetap menyala selama proses scraping `[asumsi, verifikasi di Phase 0]`. | Tinggi | Melakukan pengecekan status ADB dan layar perangkat di awal eksekusi skrip serta menjaga perangkat tetap terisi daya. |
| **Risiko Pembatasan Akun** | Pinterest mendeteksi aktivitas berulang yang terlalu cepat dan membatasi tampilan hasil atau meminta verifikasi ulang pada akun pengujian. | Tinggi | Menggunakan akun cadangan/khusus pengujian, menerapkan jeda acak 2–5 detik antar aksi, dan membatasi jumlah pin per sesi. |
| **Risiko Perubahan UI / Versi Aplikasi** | Pembaruan otomatis aplikasi Pinterest mengubah tata letak tombol atau nama elemen sehingga selektor gagal menemukan data. | Sedang | Menonaktifkan *auto-update* aplikasi Pinterest di Google Play Store selama periode proyek dan memusatkan konfigurasi selektor pada satu modul terpisah. |
| **Risiko Data Tidak Lengkap** | Beberapa pin tidak memiliki judul, deskripsi, atau komentar, atau beberapa atribut tidak ditampilkan di aplikasi mobile `[asumsi, verifikasi di Phase 0]`. | Rendah | Menerapkan validasi *null-safe* pada parser scraper dan memastikan dashboard tetap merender tabel dengan baik untuk nilai `null`. |

## 10. Rencana Milestone (23 November – 7 Desember 2026)

Seluruh aktivitas pengerjaan dijadwalkan selesai sebelum tenggat waktu pengumpulan pada **7 Desember 2026, pukul 23:00 WIB**.

| Fase | Periode Tanggal | Fokus Kegiatan | Output / Deliverable |
| :--- | :--- | :--- | :--- |
| **Phase 0: Feasibility & Verifikasi UI** | 23 Nov – 25 Nov 2026 | Pengujian koneksi ADB + `uiautomator2` ke HP Android fisik; inspeksi hierarki UI aplikasi Pinterest untuk memverifikasi seluruh field skema data; inisialisasi repositori GitHub. | Laporan hasil inspeksi field UI (`tersedia` vs `null`) dan struktur repositori GitHub siap pakai. |
| **Phase 1: Pengembangan Core Scraper** | 26 Nov – 30 Nov 2026 | Implementasi alur pencarian `[KEYWORD/TOPIK SCRAPING]`, pengguliran pin, ekstraksi detail pin dan komentar, penanganan `null`, jeda etika, dan penyimpanan ke database lokal. | Skrip scraper Python berjalan stabil dan berhasil mengumpulkan minimal 50 pin unik beserta komentar. |
| **Phase 2: Pengembangan Dashboard Berlogin** | 1 Des – 3 Des 2026 | Pembuatan sistem autentikasi login/logout (dengan *password hashing*), halaman ringkasan statistik, tabel pin, detail komentar, dan fitur pencarian/filter. | Aplikasi web dashboard lokal terintegrasi penuh dengan database hasil scraping. |
| **Phase 3: Integrasi & Pengujian End-to-End** | 4 Des – 5 Des 2026 | Pengujian alur lengkap dari scraping perangkat Android hingga penampilan data di dashboard; perbaikan *bug* dan verifikasi seluruh *Acceptance Criteria*. | Sistem terintegrasi bebas *bug* kritis dan seluruh anggota telah melakukan *commit* kode di GitHub. |
| **Phase 4: Dokumentasi, ZIP, & Buffer** | 6 Des – 7 Des 2026 (maks. pukul 20:00 WIB) | Penulisan dokumentasi lengkap proyek, pembersihan kredensial sensitif, pengemasan `kelompok3_TugasKelompok.zip`, dan waktu cadangan (*buffer*) 3 jam sebelum tenggat 23:00 WIB. | Arsip `kelompok3_TugasKelompok.zip` dan repositori GitHub final siap dikumpulkan. |

## 11. Pembagian Tugas Anggota

Pembagian tugas disusun agar setiap anggota Kelompok 3 memiliki tanggung jawab teknis pada penulisan kode yang tercatat jelas pada riwayat *commit* GitHub.

| Anggota | Peran Utama | Tanggung Jawab Kode & Kontribusi GitHub |
| :--- | :--- | :--- |
| **Desmiwa Azhar (Stat 24)** | Lead Scraper & Integrasi Perangkat | Mengembangkan modul koneksi ADB/`uiautomator2`, navigasi pencarian kata kunci, mekanisme pengguliran layar aplikasi Pinterest, serta pengujian konektivitas perangkat Android. |
| **Zahrul Riskya Rahmandira (Stat 24)** | Parser Data & Manajemen Database | Mengembangkan modul ekstraksi metadata pin dan komentar, validasi nilai `null`, logika deduplikasi, serta perancangan skema dan penyimpanan database lokal. |
| **Justicia Nadien Azzahra (Stat 25)** | Backend Dashboard & Autentikasi | Mengembangkan struktur aplikasi web dashboard, logika login/logout, *password hashing*, proteksi rute sesi, serta kueri dan penyajian API/data ke tampilan. |
| **Siska Ayu Ramadhani (Stat 25)** | Frontend Dashboard & QA / Dokumentasi | Mengembangkan antarmuka halaman login, tabel daftar pin, tampilan detail komentar, fitur pencarian/filter, pengujian *end-to-end*, serta penyusunan dokumentasi akhir dan pengemasan ZIP. |

## 12. Acceptance Criteria Akhir dan Open Questions

### 12.1 Acceptance Criteria Akhir

* \[ \] Perangkat Android fisik dengan aplikasi Pinterest yang sudah login manual berhasil dikendalikan oleh skrip Python melalui koneksi USB.
* \[ \] Skrip scraper berhasil mengekstrak minimal 50 pin unik beserta komentar yang tersedia untuk topik `[KEYWORD/TOPIK SCRAPING]` tanpa menyebabkan aplikasi *crash*.
* \[ \] Seluruh field yang tidak tersedia di antarmuka aplikasi tersimpan secara konsisten sebagai `null` sesuai skema data.
* \[ \] Dashboard web berjalan secara lokal dan memblokir akses ke halaman data apabila pengguna belum melakukan login.
* \[ \] Password pengguna dashboard tersimpan dalam bentuk *hash* dan tidak ada kredensial sensitif yang terunggah ke GitHub.
* \[ \] Dashboard menampilkan ringkasan statistik, daftar pin, serta rincian komentar untuk setiap pin dengan akurat.
* \[ \] Seluruh anggota Kelompok 3 (Desmiwa Azhar, Zahrul Riskya Rahmandira, Justicia Nadien Azzahra, Siska Ayu Ramadhani) memiliki riwayat *commit* kode yang terverifikasi di repositori GitHub.
* \[ \] Dokumentasi proyek lengkap dan arsip `kelompok3_TugasKelompok.zip` telah siap sebelum **7 Desember 2026, pukul 23:00 WIB**.

### 12.2 Open Questions (Untuk Dijawab pada Phase 0)

1. **Identitas Proyek:** Apa nama resmi tools (`[NAMA TOOLS]`) dan kata kunci spesifik (`[KEYWORD/TOPIK SCRAPING]`) yang ditetapkan oleh Kelompok 3?
2. **Ketersediaan Atribut di UI:** Dari hasil inspeksi langsung pohon elemen UI aplikasi Pinterest di perangkat pengujian, atribut mana saja (`pin_url`, `user_id`, `board`, `tanggal`, `reaksi`) yang benar-benar tampil dan mana yang harus ditetapkan menjadi `null`?
3. **Mekanisme Pengambilan `pin_url`:** Apakah tautan pin perlu diambil melalui tombol *Bagikan (Share) -> Salin Tautan (Copy Link)* ke *clipboard* Android, atau sudah melekat pada atribut elemen layar?
4. **Struktur Tampilan Komentar:** Bagaimana perilaku gulir (*scrolling*) pada panel komentar aplikasi Pinterest di perangkat pengujian, dan apakah balasan komentar (*nested replies*) ikut diambil atau cukup komentar tingkat utama?
5. **Pilihan Kerangka Kerja Dashboard:** Kerangka kerja web Python ringan apa (misalnya Flask atau FastAPI) yang disepakati tim untuk mengimplementasikan dashboard berlogin?