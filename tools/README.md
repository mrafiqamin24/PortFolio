# tools

Alat pembuat foto hero. Tidak dipakai oleh situs saat berjalan.

| Berkas | Fungsi |
|---|---|
| `tajamkan.py` | Memperbesar foto 4x dengan Real-ESRGAN (PyTorch, bobot resmi `RealESRGAN_x4plus.pth`) |
| `satukan.py` | Menyatukan potongan rinci ke foto siang, lalu memindahkan detailnya ke foto malam |
| `hero.py` | Menyamakan letak, memperpanjang langit, menggambar tepi sungai, membuat peta air dan lampu |

Urutan: `tajamkan.py`, `satukan.py`, lalu `hero.py`. Hasilnya disalin ke `img/hero/`. Foto mentah ada di Canva pemilik
dan tidak disimpan di repo. Screenshot proyek diambil dengan Playwright lalu dikonversi ke WebP; asalnya dicatat di
sidecar `.json` di samping tiap berkas.
