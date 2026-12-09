# Portfolio: Rahmat Dipo Setyadin

Website statis (HTML, tanpa build). Isi folder:
- `index.html`: seluruh halaman
- `assets/photo.jpg`: foto profil
- `assets/tableau/*.webp`: gambar pratinjau dashboard Tableau
- `CNAME`: subdomain untuk GitHub Pages (`dipo.kawanlive.id`)

## Mengubah isi
Buka `index.html`, cari blok `/* ===== Edit here ===== */`:
- `LINKEDIN`: URL profil LinkedIn
- `DASHBOARDS`: daftar dashboard Tableau Public. Dari link `public.tableau.com/views/<wb>/<sheet>`,
  isi `wb` dan `sheet`. Gambar pratinjau disimpan di `assets/tableau/<wb>.webp`
  (bisa diunduh dari `https://public.tableau.com/views/<wb>/<sheet>.png`), atau pakai `noimg:1`.

## Online di dipo.kawanlive.id (GitHub Pages)
1. Buat repo baru di GitHub (misalnya `portfolio`), upload semua isi folder ini termasuk `CNAME`.
2. Repo > Settings > Pages > Source: Deploy from a branch, branch `main`, folder `/ (root)`.
3. Di Custom domain isi `dipo.kawanlive.id`, Save.
4. Di panel DNS domain kawanlive.id, tambahkan record:
   - Type `CNAME`, Name/Host `dipo`, Value/Target `<username-github>.github.io`
5. Tunggu DNS aktif (beberapa menit sampai beberapa jam), lalu centang Enforce HTTPS.

Ganti subdomain: ubah isi file `CNAME`, Custom domain di GitHub, Name di record DNS, dan
`canonical`/`og:image` di bagian atas `index.html`.
