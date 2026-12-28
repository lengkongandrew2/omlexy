# Claude Code · Handover Taman Kenangan

Gunakan bahasa Indonesia. Lanjutkan dari repositori ini. Pemilik memilih GitHub Pages sebagai satu-satunya tujuan rilis. Jangan gunakan GPT Site. Pertahankan perubahan pengguna dan periksa git status sebelum menyunting.

## Mulai di sini

- [Situs keluarga](https://lengkongandrew2.github.io/omlexy/) dan [riwayat deployment](https://github.com/lengkongandrew2/omlexy/actions).
- Cabang main menyimpan proyek. Versi awal yang dipublikasikan berasal dari main b0c7fcd, folder Web. GitHub Pages membaca root cabang gh-pages. Cabang ini berisi isi folder Web, .nojekyll dan version.json. Push ke main saja belum memperbarui situs.
- Baca README.md untuk PRD, ukuran dan perintah Blender. Klon repo saat bekerja di mesin baru. Jangan memakai ZIP lama karena masih memuat tulisan sementara.
- Jalankan dari root dengan Python 3.

```sh
git status --short
python verify.py
python -m http.server 8080 --directory Web
```

Buka http://localhost:8080/ melalui HTTP. Tidak perlu npm. Pertahankan URL aset relatif agar berfungsi di subfolder /omlexy/.

## Keputusan keluarga

Taman 4 × 5 m, dua makam paralel 2,40 × 1 m dengan tanah terbuka dan bunga putih. Pertahankan pagar hitam pendek, gerbang, bangku, area doa dan jalur. Ini studi konsep. Ukuran lapangan dan struktur belum disahkan. Jangan menyimpulkan kedua makam satu liang.

| Tombol | Nama | Lahir | Meninggal |
| --- | --- | --- | --- |
| Papa | Jusop Pojoh | 9 Februari 1925 | 29 Maret 1996 |
| Mama | Carolin Warouw | 17 September 1928 | 10 Desember 2026 |

Tahun 1996 menggantikan 1997. Tulisan nisan memakai rancangan keluarga (Blender/ukiran.png) yang dijiplak carving.py menjadi geometri. Gambar aslinya menulis December; keluarga memilih Desember. Sinkronkan perubahan dengan Web/ui.js, Web/light.js, README dan render. Jangan menambah data pribadi atau mengunggah percakapan keluarga.

Pilihan desain (28 Desember 2026):

- Nisan dan makam: A Garden Granite, B Black Heritage, C Quiet Modern dengan bedengan ber-kerb (ukuran asli), serta D Garden Lawn: nisan lebar beratap landai 100 × 80 × 14 cm, badan makam rumput rata tanah, bunga hanya di kaki nisan.
- Denah: 1 pintu di samping (asli), 2 pintu tepat di tengah dengan jalur 90 cm di antara kedua makam. Pagar tetap mengelilingi 4 × 5 m. Papa di kiri dan Mama di kanan bila dilihat dari pintu.
- Latar: taman atau gunung. Halaman memakai panel hitam dengan pilihan logam sesuai gambar acuan pemilik.

## Peta proyek

- Web/index.html, style.css, ui.js mengatur navigasi dan pilihan. Model 3D terbuka pertama. Render adalah tombol di kanan atas. Denah berukuran, pintu, cahaya sore, ukuran dan simpan gambar ada di Menu.
- Web/world.js memegang kamera, label ukuran, denah dan siklus gambar. Web/garden.js adalah renderer WebGL 2. Web/model.js membaca Taman.bin, menentukan bagian yang tampil (shown) dan memindahkan makam serta pintu untuk denah 2 (arrange). Web/basic.js dan light.js adalah cadangan rasterisasi CPU serta denah.
- Web/Taman.bin (TMN1, gzip, sekitar 4,5 MB) berisi semua bagian beserta warna dan oklusi per titik, dipakai WebGL, Unity dan cadangan CPU. Tiap bagian bisa bertanda l (denah 1 atau 2), d (huruf nisan) dan w (P atau M). Bagian tanpa tanda selalu tampil. Bentuk yang sama disimpan sekali.
- Web/tex berisi tekstur batu dan tanaman, ground_1, 1d, 2, 2d.jpg (oklusi tanah per denah; d untuk nisan D), strip panorama dan env_*.bin (peta cahaya RGBE). Berkas berakhiran _s untuk ponsel. Semua dibuat oleh skrip di repo ini, tanpa aset pihak lain.
- Nama JPEG: huruf nisan, denah 1 atau 2, latar 0 taman atau 1 gunung (contoh D21.jpg). Akhiran P dan M adalah detail tulisan Papa dan Mama. Dibuat dengan Cycles pada kamera tetap. Pergeseran orbit atau waktu di 3D tidak mengubah render. Tidak ada latar air.
- Unity (6000.6.3f1) memuat Taman.bin, tekstur, panorama dan peta cahaya yang sama dengan situs, jadi tanaman tidak punya salinan terpisah. Assets/Scripts/Taman.cs dan Resources/Taman.shader adalah terjemahan Web/garden.js; Memorial.cs mengatur kamera, sentuhan dan hubungan dengan halaman. Bila mengubah cahaya, material atau kamera di web, ubah juga di sana. Koordinatnya memakai kaidah tangan kanan Three.js dan digambar lewat CommandBuffer, sehingga objek tidak tampak di jendela Scene.
- Buka folder Unity, pilih WebGL, Garden → Create and open scene lalu Play. Garden → Build WebGL menulis Web/Player (tidak masuk Git). Web/engine.js tetap memilih Three.js; hasil build hanya dibuka dengan ?unity. Jangan menjadikannya versi publik sebelum uji ponsel, memori dan persetujuan pemilik.
- Gambar uji tanpa membuka editor: Unity -batchmode -quit -projectPath Unity -executeMethod BuildGarden.Capture -out <folder>.

## Urutan pembuatan aset

Blender/Garden.blend adalah sumber nisan, pagar, jalur dan bangku. **Jangan menjalankan Blender/garden.py**: skrip awal itu menulis ulang berkas dari nol dengan tulisan lama. Ukiran, nisan D dan denah 2 ada di Blender/denah.py yang dipanggil nature.py. nature.py aman dijalankan ulang.

```sh
python Blender/textures.py                                     # tekstur, perlu numpy dan pillow
python Blender/carving.py                                      # ukiran.png menjadi ukiran.json
blender -b --factory-startup -P Blender/panorama.py -- env day # lalu env evening
blender -b --factory-startup -P Blender/panorama.py -- mountain day 8192 24   # juga garden/mountain x day/evening
blender -b --factory-startup -P Blender/pack.py                # strip dan peta cahaya ke Web/tex
blender -b --factory-startup Blender/Garden.blend -P Blender/nature.py        # simpan .blend, Taman.bin, ground_*.jpg
blender -b --factory-startup Blender/Garden.blend -P Blender/render.py -- A10 A11 A20 A21   # lalu B, C, D
blender -b --factory-startup Blender/Garden.blend -P Blender/detail.py   # detail Papa dan Mama, A sampai D
python verify.py
```

- OMLEXY_THREADS membatasi jumlah thread. Hasil sementara ada di Blender/cache yang tidak masuk Git.
- verify.py memeriksa ukuran tiga nisan asli, pagar dan jalur terhadap Blender/ukuran.json (toleransi 1 mm), letak ukiran, simetri denah 2, nama serta tanggal di ui.js dan kelengkapan gambar. Ejaan pada geometri tetap harus dilihat langsung.
- Pada denah 2 langit dan matahari diputar 72 derajat (TURN) supaya muka nisan terkena cahaya. Nilai ini, matahari, skala strip dan kamera utama ada di Blender/shared.py, Blender/denah.py, Web/garden.js dan Web/world.js. Ubah bersama agar model dan panorama tetap menyatu.

## Cara kerja renderer

- Selama kamera bergerak: satu frame dengan MSAA, bayangan matahari dan oklusi yang sudah dihitung. Resolusi turun otomatis bila perangkat lambat.
- Setelah diam: sampai 64 sampel (40 di ponsel) digabung. Tiap sampel menggeser piksel, posisi matahari pada cakramnya, dan satu arah cahaya langit dengan bayangan sendiri. Hasilnya bayangan lembut dan oklusi langit yang nyata, lalu proses berhenti.
- Batu memakai proyeksi sumbu dominan dalam meter, sehingga ukuran butir sama di semua bidang. Tepi padang melebur ke panorama menurut arah pandang.
- Jangan mengklaim SSS fisik penuh atau refleksi planar. Daun memakai pendekatan cahaya tembus.

## Prioritas berikutnya

1. Uji di ponsel nyata: 4 nisan × 2 denah × 2 latar, orbit, zoom, gerbang, nama, ukuran, denah dan simpan gambar. Periksa juga mode CPU.
2. Minta pendapat keluarga tentang keterbacaan nama, warna batu dan suasana sebelum menyempurnakan lebih jauh.
3. Uji versi Unity (?unity) di ponsel nyata sebelum mempertimbangkannya sebagai versi publik. Build, kontrol, label, simpan gambar dan cadangan ke Three.js sudah diuji di desktop. Jaga agar rilis publik tetap bisa dibuka selama pengujian.

## Rilis dari main yang sudah diuji dan di-push

Contoh Bash berikut menggunakan worktree baru dan hanya mengambil isi Web dari origin/main. Periksa dahulu perubahan langsung di gh-pages. Pertahankan berkas konfigurasi hosting. Jangan force push.

```bash
set -eu
git fetch origin main gh-pages
src=$(git rev-parse origin/main)
out=$(mktemp -d)
git worktree add --detach "$out" origin/gh-pages
git archive "$src:Web" | tar -x -C "$out"
touch "$out/.nojekyll"
printf '{"source":"%s","path":"Web"}\n' "$src" > "$out/version.json"
git -C "$out" add -A
git -C "$out" diff --cached --stat
git -C "$out" diff --cached --check
```

Periksa daftar sebelum melanjutkan di shell yang sama. Perintah di atas tidak menghapus aset lama. Jika ada penghapusan di Web, hapus hanya file terkait di worktree rilis.

```bash
git -C "$out" commit -m "Publish Web from $src"
git -C "$out" push origin HEAD:gh-pages
git worktree remove "$out"
```

Pastikan Actions → pages build and deployment sukses. Cek /omlexy/version.json, buka situs tanpa login lalu uji Model 3D dan Render → Papa/Mama. Bila gagal, cek Settings → Pages → Deploy from a branch → gh-pages → / (root). Pulihkan rilis bermasalah dengan git revert pada commit rilis di gh-pages dan push biasa. Jangan mengubah riwayat main.
