# Taman Kenangan · Omlexy

## PRD revisi 4 · 28 Desember 2026

Keluarga dapat membandingkan tiga pilihan nisan untuk Jusop Pojoh (9 Februari 1925 – 29 Maret 1996) dan Carolin Warouw (17 September 1928 – 10 Desember 2026) di lahan 4 × 5 m. Dua makam sejajar sepanjang sisi 4 m, masing-masing sepanjang 2,40 m. Bagian tengah terbuka untuk tanah, daun dan bunga putih. Pagar rendah, gerbang, jalur dan bangku membentuk area kunjungan. Semua ukuran adalah usulan awal yang perlu dicocokkan dengan survei lokasi sebelum pekerjaan fisik.

### Kriteria penerimaan

1. Buka 3D terlebih dahulu. Putar dan perbesar model, periksa kedua nama dari dekat, lalu cek ukuran di denah.
2. Ganti model A, B dan C. Bandingkan batu abu-abu, hitam dan terang dengan posisi makam yang sama.
3. Pilih taman rumput atau pegunungan. Tombol Papa dan Mama menampilkan detail tulisan di Model 3D maupun Render. Enam kombinasi tersebut memiliki render Cycles masing-masing. Render memakai kamera presentasi dan pencahayaan siang tetap. Pilihan orbit, gerbang dan waktu di 3D tidak mengubah JPEG.
4. Periksa keterbacaan nama dan skala pada desktop serta ponsel sebelum persetujuan keluarga. Uji WebGL Unity pada perangkat sasaran masih diperlukan.

### Audit visual

- Nisan, huruf timbul, pagar, bangku, jalur dan ukuran berasal dari model Blender yang sama seperti sebelumnya. verify.py membandingkannya dengan toleransi 1 mm.
- Tekstur granit, granit hitam poles, batu terang, beton, andesit, kayu, tanah dan rumput dibuat prosedural dalam skala nyata, lengkap dengan peta normal dan kekasaran.
- Rumpun bunga, semak, pakis, ilalang dan rumput adalah geometri daun demi daun. Panorama gunung, hutan dan awan dirender di Cycles.
- Three.js WebGL 2 memakai cahaya langit dari peta cahaya, oklusi ambien dari Blender dan warna AgX. Saat kamera diam, puluhan sampel digabung untuk bayangan lembut dan tepi halus. Cahaya tembus daun adalah pendekatan visual. Tidak ada simulasi SSS penuh, refleksi planar, air atau caustics.
- Dua belas render Cycles memakai model, kamera dan panorama yang sama, dengan penghilang noise OpenImageDenoise.
- Mode perangkat lunak (tanpa WebGL 2) tetap memakai model dan tanaman lama yang lebih sederhana. Unity belum terverifikasi.

## Menjalankan web

Dari folder ini jalankan `python -m http.server 8080 --directory Web` dan buka http://localhost:8080/. Jalankan `python verify.py` untuk memeriksa ukuran, indeks, nama, tanggal dan kelengkapan gambar.

## Blender

Buka Blender/Garden.blend (4.2 atau lebih baru). Urutan lengkap pembuatan tekstur, panorama, tanaman, ekspor dan render ada di CLAUDE.md. Blender/garden.py adalah generator awal yang menulis ulang model dari nol dan membutuhkan font Liberation Serif. Untuk perubahan tanaman, material atau cahaya pakai Blender/nature.py.

## Unity WebGL

Sumber proyek tersedia di Unity. Build belum dijalankan karena editor dan modul WebGL tidak tersedia di lingkungan pembuatan. Buka dengan Unity 2022.3.62f1 dan WebGL Build Support, pilih WebGL di Build Settings lalu Switch Platform. Pilih Garden → Create and open scene dan tekan Play. Menu Garden → Build WebGL membuat ulang scene, menulis Web/Player dan mengaktifkan loader Web/engine.js. Pertahankan nama objek Memorial untuk komunikasi antarmuka. Sajikan Web melalui HTTP dengan MIME application/wasm untuk berkas wasm. Versi web sebelum build menggunakan Three.js.

## GitHub

Sumber: https://github.com/lengkongandrew2/omlexy cabang main. Situs: https://lengkongandrew2.github.io/omlexy/ dari cabang gh-pages. Langkah rilis ada di CLAUDE.md.
