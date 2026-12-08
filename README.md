# SongketGAN

StyleGAN2-ADA untuk mempelajari motif songket dari 7.519 gambar hasil crawling, lalu diaudit ulang: satu bug sampling diperbaiki, klaim diuji, dan batasnya ditulis.

- Studi kasus: [`portfolio/index.html`](portfolio/index.html)
- Catatan wawancara: [`DEFENSE.md`](DEFENSE.md)
- Skripsi: dokumen asli tidak disertakan di repo ini (data pribadi)

## Status

| Bagian | Status |
|---|---|
| Checkpoint 001818 dimuat dan inference deterministik | Terverifikasi di repo ini |
| Audit dataset (7.519 file, 5.954 unik) | Terverifikasi di repo ini |
| Sampling uniform ke normal | Diperbaiki di `infer.py` dan `app.py` |
| FID 38,50 dan IS 4,32 ± 0,07 | Dilaporkan di skripsi, belum dijalankan ulang di environment ini |
| Uji manusia dengan pengrajin | Belum dilakukan |

## Temuan utama

Aplikasi versi skripsi memakai:

```python
z = np.random.default_rng(seed).random((1, G.z_dim))  # uniform 0..1
```

StyleGAN2 dilatih dengan `z ~ N(0, 1)`. Untuk seed yang sama, mengganti sampling ke normal mengubah output dari pola datar menjadi tekstur yang lebih menyerupai tenun. Perbaikannya ada di [`songketgan/infer.py`](songketgan/infer.py):

```python
g = torch.Generator().manual_seed(seed)
z = torch.randn(1, z_dim, generator=g)
```

## Yang berubah pada rebuild 2026

- Sampling latent diperbaiki dan dibuat deterministik per seed.
- CLI `infer.py` ditambahkan; Flask memakai helper yang sama.
- Input Flask divalidasi, path download diamankan, secret key tidak lagi hardcoded.
- Dataset diaudit: 7.519 file, 5.954 unik, 1.565 duplikat persis.
- Studi kasus visual dan catatan wawancara ditambahkan.
- FID/IS tidak dijalankan ulang; angkanya tetap dari skripsi dan ditandai sebagai laporan skripsi.


## Dataset

- 7.519 file di `dataset_256/`, semuanya 256×256.
- 5.954 gambar unik setelah hashing SHA-256.
- 1.565 duplikat persis.
- Sumber: crawling internet. Banyak berupa pola vektor, gambar stok, dan watermark, bukan foto kain tenun.
- Dataset tidak didistribusikan ulang karena lisensi gambar tidak jelas. Skrip audit ada di [`scripts/audit_dataset.py`](scripts/audit_dataset.py).

## Menjalankan

### 1. Checkpoint

Letakkan checkpoint di:

```
songketgan/models/network-snapshot-001818.pkl
```

File berukuran sekitar 295 MB dan tidak masuk git. Unggah ke GitHub Releases atau simpan di storage terpisah. Jangan commit ke repo.

### 2. CLI

```bash
cd songketgan
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements-infer.txt

python infer.py --seeds 42,777 --truncation_psi 0.7 --outdir out
```

Output: `out/songket_seed_42.png`, `out/songket_seed_777.png`.

Di laptop uji (i5-7300U, tanpa GPU), satu gambar 256×256 membutuhkan sekitar 4,3 menit. GPU sangat disarankan.

### 3. Aplikasi Flask

```bash
cd songketgan
python app.py
```

Buka `http://127.0.0.1:5000`. Form menerima 1 sampai 8 seed dan truncation 0 sampai 1.5. Set `FLASK_DEBUG=1` hanya untuk pengembangan lokal. Set `SECRET_KEY` di produksi.

### 4. Portofolio statis

```bash
python -m http.server 8000 --directory portfolio
```

Buka `http://127.0.0.1:8000`. Halaman ini memakai gambar yang sudah dihasilkan, jadi tidak butuh model atau server inference.

### 5. Tes

```bash
cd songketgan
python -m pytest test_infer.py -q
```

## Metrik

Dari skripsi, pada checkpoint `network-snapshot-001818.pkl`:

| Metrik | Nilai | Catatan |
|---|---|---|
| FID 50k | 38,50 | Semakin rendah semakin baik; belum ada baseline sebelum fine-tune |
| IS 50k | 4,32 ± 0,07 | Semakin tinggi semakin baik; ideal di atas 5; lemah untuk tekstur |

FID dan IS tidak dijalankan ulang di repo ini. Skrip metrik NVIDIA ada di `songketgan/calc_metrics.py`, tetapi butuh dataset dalam format zip dan waktu komputasi yang jauh lebih besar daripada inference.

## Struktur

```
songket/
  portfolio/              # studi kasus statis
  songketgan/             # kode StyleGAN2-ADA, app Flask, infer.py
  scripts/                # audit dataset dan utilitas
  DEFENSE.md              # catatan untuk wawancara
  README.md
```

Dataset, checkpoint, `.venv`, dan output besar diabaikan oleh `.gitignore`.

## Batasan

- Dataset tidak bersih: duplikat, watermark, campuran foto dan pola vektor.
- Tidak ada baseline FID sebelum fine-tune.
- IS bukan metrik yang tepat untuk menilai kualitas tenun.
- Belum ada evaluasi buta bersama pengrajin atau desainer.
- Resolusi 256px dan inference CPU lambat.

## Lisensi dan atribusi

Kode StyleGAN2-ADA berasal dari [NVIDIA StyleGAN2-ADA PyTorch](https://github.com/NVlabs/stylegan2-ada-pytorch) dan tunduk pada [NVIDIA Source Code License](LICENSE-NVIDIA.txt). Lisensi tersebut membatasi penggunaan untuk riset dan evaluasi non-komersial. Gambar dataset tidak didistribusikan ulang.
