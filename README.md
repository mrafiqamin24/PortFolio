# Portofolio — Muhammad Rafiq Amin

Halaman portofolio statis: HTML, CSS, dan JavaScript tanpa framework dan tanpa build step.
Live di https://mra1.my.id (GitHub Pages di belakang Cloudflare). Alamat lama
`portfolio.ownertech.id` dialihkan 301 ke alamat baru.

## Bentuk halaman

Kertas hangat, garis putus-putus, dan satu foto kampung usaha di tepi sungai yang hidup: air bergelombang,
matahari terbenam di balik gunung, bulan terbit, lalu lampu menyala. Tombolnya sekaligus mengganti mode siang dan malam.

| Berkas | Fungsi |
|---|---|
| `index.html` | Beranda: kalimat utama, proyek pilihan, cara kerja, Ownertech.id, server, layanan |
| `rilis.html` | Semua proyek dari yang terbaru, dengan saringan status |
| `server.html` | Diagram, spesifikasi, hal yang sudah diuji, pelajaran |
| `keahlian.html` | Keahlian beserta proyek yang memakainya |
| `kontak.html` | Semua kontak |
| `cv.html`, `cv-en.html`, `cv.css` | CV satu halaman format Harvard, Indonesia dan Inggris |
| `cv/` | PDF kedua CV, dicetak ulang setiap isi CV berubah |
| `style.css` | Seluruh gaya dan animasi |
| `langit.js` | Hero siang dan malam (WebGL) serta pergantian tema |
| `script.js` | Menu HP, geser proyek, tab, saringan, dan kemunculan saat digulir |
| `fonts/` | Mona Sans dan Source Serif 4 (ukuran display), keduanya OFL |
| `img/` | Foto hero (`hero/`), foto layar, logo. Asal tiap gambar ada di berkas `.json` di sebelahnya |

## Mengubah isi

- Proyek baru: salin satu `<article class="project">` di `rilis.html`, isi `data-status` dengan `live`, `progress`,
  `demo`, `private`, atau `public`. Tambahkan kelas `wide` jika punya daftar Masalah, Solusi, Hasil. Lalu perbarui
  angka di tombol saringan dan tautan "Semua ... proyek" di `index.html`.
- Kepala dan kaki halaman sama di lima berkas. Tandai halaman aktif dengan `aria-current="page"`.
- `data-rv` di sebuah elemen membuatnya muncul saat digulir. Tanpa JavaScript isinya tetap tampil.

## Penting saat terbit: naikkan penanda versi

Cloudflare menyimpan HTML 10 menit, tetapi CSS dan JS 4 jam. **Setiap kali mengubah `style.css`, `script.js`, `langit.js`, atau foto hero,
ganti semua `?v=...` di keenam berkas HTML.** Nilai terakhir: `20261202e`.

## Menjalankan lokal

```powershell
python -m http.server 4173
```

Lalu buka `http://localhost:4173`.
