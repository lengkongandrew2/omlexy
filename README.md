# Taman Kenangan · Omlexy

## PRD revisi 3 · 28 Desember 2026

Keluarga dapat membandingkan tiga pilihan nisan untuk Jusop Pojoh (9 Februari 1925 – 29 Maret 1996) dan Carolin Warouw (17 September 1928 – 10 Desember 2026) di lahan 4 × 5 m. Dua makam sejajar sepanjang sisi 4 m, masing-masing sepanjang 2,40 m. Bagian tengah terbuka untuk tanah, daun dan bunga putih. Pagar rendah, gerbang, jalur dan bangku membentuk area kunjungan. Semua ukuran adalah usulan awal yang perlu dicocokkan dengan survei lokasi sebelum pekerjaan fisik.

### Kriteria penerimaan

1. Buka 3D terlebih dahulu. Putar dan perbesar model, periksa kedua nama dari dekat, lalu cek ukuran di denah.
2. Ganti model A, B dan C. Bandingkan batu abu-abu, hitam dan terang dengan posisi makam yang sama.
3. Pilih taman rumput atau pegunungan. Tombol Papa dan Mama menampilkan detail tulisan di Model 3D maupun Render. Enam kombinasi tersebut memiliki render Cycles masing-masing. Render memakai kamera presentasi dan pencahayaan siang tetap. Pilihan orbit, gerbang dan waktu di 3D tidak mengubah JPEG.
4. Periksa keterbacaan nama dan skala pada desktop serta ponsel sebelum persetujuan keluarga. Uji WebGL Unity pada perangkat sasaran masih diperlukan.

### Audit visual

- Blender 4.3 menghasilkan profil nisan, huruf timbul, tepi batu, pagar, bangku dan vegetasi. Cycles menghitung pencahayaan enam gambar 1600 × 1000. Sedikit noise dapat terlihat pada bayangan dan rumput.
- Three.js WebGL menggunakan material PBR, noise, normal dan roughness map, AO tekstur dan bayangan kontak, tanaman instanced, pencahayaan tepi daun, relief pegunungan, kabut pada punggung bukit, PCF soft shadow, ACES dan bloom. Transmisi daun adalah pendekatan visual. Tidak ada simulasi SSS penuh atau refleksi planar. Tidak ada air atau caustics.
- Mode perangkat lunak menyederhanakan pencahayaan dan detail. Pengujian browser di lingkungan ini memakai mode tersebut. Kesetaraan warna dan performa GPU serta Unity belum terverifikasi.

## Menjalankan web

Dari folder ini jalankan `python -m http.server 8080 --directory Web` dan buka http://localhost:8080/. Jalankan `python verify.py` untuk memeriksa kesamaan mesh Unity dan web, indeks segitiga dan keberadaan enam JPEG.

## Blender

Buka Blender/Garden.blend. Untuk membuat ulang dari awal, jalankan perintah berikut dari folder proyek. Simpan salinan perubahan manual terlebih dahulu karena generator menulis ulang model dan data mesh. Generator memakai Web/plants.json dan font Liberation Serif di Linux. Sesuaikan fontpath untuk sistem lain.

```sh
blender -b -t 8 -P Blender/garden.py
blender -b Blender/Garden.blend -t 8 -P Blender/render.py -- A0 A1 B0 B1 C0 C1
blender -b Blender/Garden.blend -t 8 -P Blender/detail.py
```

## Unity WebGL

Sumber proyek tersedia di Unity. Build belum dijalankan karena editor dan modul WebGL tidak tersedia di lingkungan pembuatan. Buka dengan Unity 2022.3.62f1 dan WebGL Build Support, pilih WebGL di Build Settings lalu Switch Platform. Pilih Garden → Create and open scene dan tekan Play. Menu Garden → Build WebGL membuat ulang scene, menulis Web/Player dan mengaktifkan loader Web/engine.js. Pertahankan nama objek Memorial untuk komunikasi antarmuka. Sajikan Web melalui HTTP dengan MIME application/wasm untuk berkas wasm. Versi web sebelum build menggunakan Three.js.

## GitHub

Tujuan https://github.com/lengkongandrew2/omlexy. Jika repositori masih kosong, dari folder ini dengan akun yang memiliki akses tulis jalankan perintah berikut. Jika sudah ada commit di server, klon dahulu dan gabungkan perubahan tanpa force push.

```sh
git init -b main
git add .
git commit -m "Taman Kenangan — Blender, Unity and interactive web"
git remote add origin https://github.com/lengkongandrew2/omlexy.git
git push -u origin main
```
