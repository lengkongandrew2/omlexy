# Taman Kenangan · Omlexy

## PRD revisi 5 · 28 Desember 2026

Keluarga dapat membandingkan pilihan nisan, denah dan latar untuk Jusop Pojoh (9 Februari 1925 – 29 Maret 1996) dan Carolin Warouw (17 September 1928 – 10 Desember 2026) di lahan 4 × 5 m.

- **Nisan dan makam:** A, B dan C memakai bedengan 2,40 × 1 m dengan tanah, daun dan bunga putih. D memakai nisan lebar 100 × 80 cm, badan makam rumput, dan bunga hanya di kaki nisan.
- **Denah:** 1 dengan pintu di samping, 2 dengan pintu dan jalur 90 cm tepat di tengah.
- **Latar:** taman atau gunung.

Tulisan pada semua nisan mengikuti rancangan keluarga di Blender/ukiran.png. Semua ukuran adalah usulan awal yang perlu dicocokkan dengan survei lokasi sebelum pekerjaan fisik.

### Kriteria penerimaan

1. Buka 3D terlebih dahulu. Putar dan perbesar model, periksa kedua nama lewat Dekat, lalu cek ukuran lewat Ukur atau Menu → Buka denah berukuran.
2. Ganti nisan A sampai D, denah 1 dan 2, serta latar. Setiap gabungan memiliki render Cycles sendiri, dengan kamera dan cahaya siang tetap.
3. Periksa keterbacaan nama dan skala pada desktop serta ponsel sebelum persetujuan keluarga. Uji di ponsel nyata masih diperlukan, juga untuk versi Unity.

### Audit visual

- Nisan A sampai C, pagar, bangku, jalur dan ukuran berasal dari model Blender yang sama seperti sebelumnya. verify.py membandingkannya dengan toleransi 1 mm. Ukiran dijiplak langsung dari rancangan keluarga.
- Tekstur granit, granit hitam poles, batu terang, beton, andesit, kayu, tanah dan rumput dibuat prosedural dalam skala nyata, lengkap dengan peta normal dan kekasaran.
- Rumpun bunga, hortensia, lili, lavender, semak, pakis, rumput dan dua pohon adalah geometri daun demi daun. Panorama gunung, hutan dan awan dirender di Cycles.
- Three.js WebGL 2 memakai cahaya langit dari peta cahaya, oklusi ambien dari Blender dan warna AgX. Saat kamera diam, puluhan sampel digabung untuk bayangan lembut dan tepi halus. Cahaya tembus daun adalah pendekatan visual. Tidak ada simulasi SSS penuh, refleksi planar, air atau caustics.
- Dua puluh empat render Cycles memakai model, kamera dan panorama yang sama, dengan penghilang noise OpenImageDenoise.
- Mode perangkat lunak (tanpa WebGL 2) memakai model yang sama dengan bahan dan bayangan yang lebih sederhana. Versi Unity sudah diuji di browser desktop dan simulasi layar ponsel, belum di ponsel nyata.

## Menjalankan web

Dari folder ini jalankan `python -m http.server 8080 --directory Web` dan buka http://localhost:8080/. Jalankan `python verify.py` untuk memeriksa ukuran, indeks, nama, tanggal dan kelengkapan gambar.

## Blender

Buka Blender/Garden.blend (4.2 atau lebih baru). Urutan lengkap pembuatan tekstur, panorama, tanaman, ekspor dan render ada di CLAUDE.md. Blender/garden.py adalah generator awal yang menulis ulang model dari nol dengan tulisan lama; jangan dijalankan. Untuk perubahan tanaman, material, ukiran, nisan D atau denah 2 pakai Blender/nature.py dan Blender/denah.py.

## Unity WebGL

Proyek ada di folder Unity dan memakai Unity 6000.6.3f1 dengan WebGL Build Support. Tanaman, tekstur dan panorama dibaca dari berkas situs yang sama (Web/Taman.bin dan Web/tex), sehingga tampilannya mengikuti versi Three.js. Buka folder Unity, pilih WebGL di Build Profiles, pilih Garden → Create and open scene lalu tekan Play. Menu Garden → Build WebGL menulis Web/Player. Sajikan Web melalui HTTP lalu buka dengan akhiran ?unity untuk mencobanya. Tanpa akhiran itu situs tetap memakai Three.js, begitu juga bila build Unity tidak ada atau gagal dimuat. Pertahankan nama objek Memorial untuk komunikasi antarmuka.

## GitHub

Sumber: https://github.com/lengkongandrew2/omlexy cabang main. Situs: https://lengkongandrew2.github.io/omlexy/ dari cabang gh-pages. Langkah rilis ada di CLAUDE.md.
