# Claude Code · Handover Taman Kenangan

Gunakan bahasa Indonesia. Lanjutkan dari repositori ini. Pemilik memilih GitHub Pages sebagai satu-satunya tujuan rilis. Jangan gunakan GPT Site. Pertahankan perubahan pengguna dan periksa git status sebelum menyunting.

## Mulai di sini

- [Situs keluarga](https://lengkongandrew2.github.io/omlexy/) dan [riwayat deployment](https://github.com/lengkongandrew2/omlexy/actions).
- Cabang main menyimpan proyek. Versi awal yang dipublikasikan berasal dari main b0c7fcd, folder Web. GitHub Pages membaca root cabang gh-pages. Cabang ini berisi 38 file Web, .nojekyll dan version.json. Push ke main saja belum memperbarui situs.
- Baca README.md untuk PRD, ukuran dan perintah Blender. Bagian inisialisasi repo lama sudah tidak diperlukan. Klon repo saat bekerja di mesin baru. Jangan memakai ZIP lama karena masih memuat tulisan sementara.
- Jalankan dari root dengan Python 3.

```sh
git status --short
python verify.py
python -m http.server 8080 --directory Web
```

Buka http://localhost:8080/ melalui HTTP. Tidak perlu npm. Pertahankan URL aset relatif agar berfungsi di subfolder /omlexy/.

## Keputusan keluarga

Taman 4 × 5 m, dua makam paralel 2,40 × 1 m dengan tanah terbuka dan bunga putih. Pertahankan pagar hitam pendek, gerbang, bangku, area doa dan jalur. Ini studi konsep. Ukuran lapangan dan struktur belum disahkan. Jangan menyimpulkan kedua makam satu liang.

| Tombol | Nama | Born | Passed away |
| --- | --- | --- | --- |
| Papa | Jusop Pojoh | 9 February 1925 | 29 March 1996 |
| Mama | Carolin Warouw | 17 September 1928 | 10 December 2026 |

Tahun 1996 menggantikan 1997. Nama adalah teks di geometri Blender. Sinkronkan perubahan dengan Web/ui.js, Web/light.js, README dan render. Jangan menambah data pribadi atau mengunggah percakapan keluarga.

## Peta proyek

- Web/index.html, style.css, ui.js mengatur navigasi dan pilihan. Model 3D terbuka pertama. Render dan Denah adalah tampilan lain. Web/world.js menjalankan Three.js, Web/light.js menangani denah dan rasterisasi CPU. Gunakan Pengaturan untuk audit visual.
- A Garden Granite, B Black Heritage, C Quiet Modern. Gambar JPEG bersufiks 0 untuk taman, 1 untuk pegunungan, P untuk Papa dan M untuk Mama. Enam render lingkungan dan enam detail dibuat dengan Cycles pada kamera tetap. Pergeseran orbit atau waktu di 3D tidak mengubah render. Tidak ada latar air.
- Blender/Garden.blend dibuat dengan Blender 4.3.2. Blender/garden.py menulis ulang berkas itu dan kedua Garden.bytes. Simpan dahulu edit manual. Cek font Liberation Serif, Web/plants.json dan jalankan render.py serta detail.py sesuai README. Pastikan nama, tanggal dan spasi terbaca pada ketiga material.
- Web/Garden.bytes dan Unity/Assets/Resources/Garden.bytes harus identik. verify.py mengecek mesh, indeks dan penanda JPEG. Uji ini tidak memeriksa ejaan, performa atau kualitas tampilan.
- Web/engine.js saat ini memilih Three.js. Unity 2022.3.62f1 + WebGL Build Support belum dikompilasi atau diuji. Buka folder Unity, pilih WebGL, Garden → Create and open scene lalu Play. Garden → Build WebGL menulis Web/Player dan mengubah engine.js. Periksa player.js, Memorial.cs dan Stone.shader. Jangan mengganti versi publik sebelum uji build, MIME wasm, input sentuh, penggunaan memori dan fallback selesai.

## Prioritas berikutnya

1. Uji di Chrome desktop dengan WebGL2 dan ponsel nyata. Coba 3 model × 2 latar, orbit, zoom, gerbang, nama, ukuran, denah dan simpan gambar. Periksa juga mode CPU. Uji logika 54 kombinasi sudah dilakukan terpisah. Uji perangkat fisik masih terbuka.
2. Optimalkan muatan mesh sekitar 11 MB dan waktu respons perangkat lemah. Pertahankan cahaya natural, kontras huruf, warna segar, dedaunan dan bayangan lembut. Perbaiki noise Cycles tanpa menghilangkan detail batu. Jangan mengklaim SSS fisik penuh atau refleksi planar.
3. Lanjutkan validasi Unity di cabang pengembangan. Bandingkan skala dan kamera dengan versi Three.js. Jaga agar rilis publik tetap bisa dibuka selama pengujian.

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
