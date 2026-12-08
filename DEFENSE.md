# Catatan untuk mempertanggungjawabkan SongketGAN

Dokumen ini untuk persiapan wawancara, presentasi, atau sidang ulang. Isinya: cara menjelaskan proyek dalam 30 detik dan 2 menit, keputusan teknis, arti metrik, dan hal yang tidak boleh diklaim.

## 30 detik

"Saya melatih StyleGAN2-ADA untuk menghasilkan motif songket dari 7.519 gambar hasil crawling. Saya mengukur kualitasnya dengan FID 38,50 dan Inception Score 4,32. Saat membangun ulang proyek ini, saya menemukan dua masalah: datasetnya banyak duplikat dan pola vektor, dan aplikasi versi skripsi memakai latent vector dari distribusi yang salah. Saya perbaiki sampling-nya, dokumentasikan batasnya, dan membuat studi kasus yang bisa direproduksi."

## 2 menit

1. **Masalah.** Songket adalah tenun tradisional dengan motif yang diwariskan. Produksi manual lambat dan mahal. Pertanyaan riset: bisakah model generatif mempelajari karakter visual songket dari dataset kecil?
2. **Pendekatan.** Kumpulkan 7.519 gambar lewat crawling, resize ke 256×256, lalu fine-tune StyleGAN2-ADA dari model pretrained. Checkpoint akhir: `network-snapshot-001818.pkl`.
3. **Evaluasi.** FID 50k 38,50 dan IS 50k 4,32 ± 0,07. FID mengukur kemiripan distribusi gambar, bukan kemiripan per gambar. IS mengukur keragaman dan keterbacaan objek, bukan kualitas tenun.
4. **Temuan saat audit ulang.** (a) 1.565 file adalah duplikat persis. (b) Dataset didominasi pola vektor dan gambar stok, bukan foto kain. (c) Aplikasi memakai `z ~ Uniform(0,1)`, padahal model dilatih dengan `z ~ N(0,1)`.
5. **Perbaikan.** Sampling diganti ke normal dengan seed deterministik, truncation default 0.7, dan app Flask diperbaiki (validasi input, path traversal, secret key).
6. **Batas.** Tidak ada baseline FID sebelum fine-tune, tidak ada uji manusia dengan pengrajin, dan resolusi masih 256px.

## Apa kontribusi saya, apa milik NVIDIA

- **Milik NVIDIA:** arsitektur StyleGAN2-ADA, training loop, metrik FID/IS, dan sebagian besar kode di `songketgan/`.
- **Kontribusi saya:** pengumpulan dan penyiapan dataset, fine-tuning, aplikasi Flask, evaluasi pada checkpoint, audit dataset, perbaikan sampling, CLI inference, studi kasus, dan dokumentasi batas.
- Jangan bilang "saya membuat StyleGAN2-ADA dari nol". Itu tidak benar dan mudah terbongkar.

## Cerita bug sampling

Versi skripsi:

```python
z = np.random.default_rng(seed).random((1, G.z_dim))
```

`Generator.random` menghasilkan nilai 0 sampai 1. StyleGAN2 dilatih dengan `torch.randn`, yaitu normal dengan mean 0 dan standar deviasi 1. Setelah mapping network, distribusi `w` bergeser. Untuk seed 42, output uniform terlihat seperti pola datar; output normal terlihat lebih seperti tenun.

Kalimat yang aman: "Saya menemukan mismatch distribusi di aplikasi, bukan di model. Setelah saya samakan dengan distribusi training, hasilnya lebih dekat ke data."

Jangan bilang: "Model saya salah" atau "FID saya naik setelah fix". FID tidak diukur ulang setelah fix.

## Arti angka

### FID 38,50

- FID membandingkan mean dan covariance fitur Inception antara gambar asli dan gambar generated.
- Semakin rendah semakin baik. 0 berarti distribusinya identik.
- 38,50 adalah angka yang wajar untuk GAN 256px pada dataset kecil, tetapi tidak ada ambang universal.
- Angka ini tidak bisa dibandingkan dengan FID model lain yang memakai dataset, resolusi, atau implementasi berbeda.
- Tidak ada baseline sebelum fine-tune, jadi angka ini belum membuktikan bahwa fine-tuning menambah nilai.

### IS 4,32 ± 0,07

- IS mengukur dua hal: gambar harus jelas dikenali sebagai objek, dan kelasnya harus beragam.
- Semakin tinggi semakin baik. Di atas 4 wajar, di atas 5 ideal menurut skripsi.
- IS tidak dirancang untuk menilai tekstur atau motif. Untuk kain, IS adalah metrik pendukung, bukan bukti utama.
- Standar deviasi rendah (0,07) berarti skornya konsisten antar split, bukan berarti setiap gambar bagus.

### Yang tidak diukur

- Kemiripan motif secara budaya (apakah motifnya "benar" menurut pakem songket).
- Kegunaan bagi pengrajin.
- Keunikan dibanding motif yang sudah ada.
- Hak cipta atau plagiarisme motif.

## Pertanyaan yang mungkin muncul

**Kenapa StyleGAN2-ADA, bukan diffusion?**
"Pada 2024, StyleGAN2-ADA adalah pilihan yang praktis untuk dataset kecil dan resolusi 256px. ADA membantu stabilisasi saat data terbatas. Untuk proyek baru, saya akan membandingkan dengan diffusion atau model image-to-image, karena kualitas dan kontrolnya lebih baik sekarang."

**Kenapa 256px?**
"Keterbatasan compute saat skripsi. Model dan dataset 256px bisa dilatih di Colab. 512px akan memberi detail tenun yang lebih baik, tetapi butuh GPU dan waktu yang jauh lebih besar."

**Kenapa datasetnya crawling, bukan foto sendiri?**
"Skripsi mengejar cakupan motif yang luas. Konsekuensinya, kualitas dan lisensi data tidak terkontrol. Kalau diulang, saya akan memakai foto berlisensi atau bermitra dengan pengrajin, lalu mendokumentasikan izinnya."

**Apa masalah terbesar proyek ini?**
"Dataset. Modelnya cukup; datanya campur aduk. 1.565 duplikat, banyak pola vektor dan watermark, dan tidak ada baseline. Saya menuliskan itu di studi kasus, bukan menyembunyikannya."

**Apa yang akan kamu lakukan berbeda?**
"Pertama, kurasi dataset dan deduplikasi sebelum training. Kedua, ukur FID baseline sebelum fine-tune. Ketiga, latih di 512px dengan GPU. Keempat, uji buta dengan pengrajin untuk menilai kelayakan motif."

**Apakah ini bisa dipakai komersial?**
"Kode StyleGAN2-ADA memakai lisensi NVIDIA non-komersial. Datasetnya hasil crawling dengan lisensi tidak jelas. Jadi proyek ini untuk riset dan portfolio, bukan produk komersial."

**Apa bagian tersulit?**
"Menjaga kejujuran evaluasi. Mudah sekali membuat klaim 'tidak bisa dibedakan dari asli' karena FID di bawah 50. Saya justru menambahkan tabel klaim dan status untuk menunjukkan apa yang benar-benar didukung."

## Cara demo

1. Buka halaman portofolio.
2. Mulai dari hero: empat sampel, seed berbeda.
3. Tunjukkan seed explorer: ganti seed, gambar berubah tetapi karakter tetap.
4. Tunjukkan audit sampling: uniform vs normal untuk seed 42.
5. Tunjukkan truncation: 0.3 sampai 1.0.
6. Buka tabel klaim: tunjukkan bahwa "belum didukung" ditulis eksplisit.
7. Tutup dengan batas dan langkah berikutnya.

Waktu ideal: 3 sampai 5 menit. Jangan menjelaskan seluruh arsitektur GAN kecuali ditanya.

## Kalimat yang harus dihindari

- "Gambar ini tidak bisa dibedakan dari kain asli." Tidak ada uji manusia.
- "FID 38,5 membuktikan model lebih baik dari model lain." Tidak ada perbandingan yang adil.
- "Saya membuat StyleGAN2-ADA." Anda memakai implementasi NVIDIA.
- "Datasetnya 7.519 gambar unik." Hanya 5.954 yang unik.
- "Siap dipakai pengrajin." Belum ada uji dengan pengrajin.
- "Akurasi 99%." Tidak ada metrik akurasi dalam proyek generatif ini.

## Bukti yang bisa ditunjukkan

| Klaim | Bukti |
|---|---|
| Checkpoint berjalan | `python infer.py --seeds 42` menghasilkan gambar |
| Deterministik | `test_infer.py` lulus; seed sama menghasilkan tensor sama |
| Dataset 7.519 file | `scripts/audit_dataset.py` |
| 5.954 unik | Hash SHA-256 di skrip audit |
| Sampling diperbaiki | `infer.py` dan `app.py` |
| FID/IS | Log metrik di skripsi, checkpoint 001818 |
| Batas | Tabel klaim di halaman portofolio |
