# Proyek Akhir: Menyelesaikan Permasalahan Perusahaan Edutech

## Business Understanding
Jaya Jaya Institut adalah institusi pendidikan perguruan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni dengan reputasi baik. Tantangan terbesarnya saat ini adalah **tingginya jumlah mahasiswa yang tidak menyelesaikan studi (dropout)**. Dropout memengaruhi reputasi institusi, efektivitas penggunaan sumber daya, dan masa depan mahasiswa. Institusi ingin mengenali mahasiswa berisiko sedini mungkin agar dapat diberi bimbingan khusus.

### Permasalahan Bisnis
1. Seberapa besar tingkat dropout mahasiswa di Jaya Jaya Institut?
2. Faktor apa saja yang paling berkaitan dengan mahasiswa yang dropout?
3. Bagaimana institusi dapat memonitor performa mahasiswa secara berkala?
4. Bagaimana institusi dapat mengidentifikasi mahasiswa berisiko dropout sedini mungkin agar dapat diberikan bimbingan khusus?

### Cakupan Proyek
**Tahapan:** data understanding, data preparation, EDA dengan uji statistik (chi-square), business dashboard, modeling, evaluation, dan deployment prototype.

**Tools:** Python (pandas, scikit-learn, scipy, matplotlib, seaborn), Jupyter Notebook, Looker Studio (dashboard), Streamlit dan Streamlit Community Cloud (prototype).

**Deliverable:** `notebook.ipynb`, dataset dashboard (`data_dashboard.csv`, `faktor_dropout.csv`), dashboard Looker Studio, model (`model/dropout_pipeline.joblib`), prototype `app.py`, dan rekomendasi action items.

**Batasan:**
- Mahasiswa berstatus **Enrolled tidak dipakai untuk melatih maupun menguji model** karena status akhirnya belum diketahui. Mereka diprediksi setelah model terpilih sebagai daftar prioritas bimbingan.
- Model dibangun sebagai klasifikasi **Dropout vs Graduate** dan dirancang untuk dipakai di **akhir tahun pertama** (data semester 1 dan 2 sudah tersedia).
- Temuan bersifat asosiasi (berkaitan dengan dropout), bukan bukti sebab-akibat.

### Persiapan

Sumber data: [Jaya Jaya Institut Students' Performance](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance) (`data.csv`, 4424 baris, 37 kolom, tanpa missing value dan duplikat; dipisahkan titik koma).

Versi Python yang dipakai: **3.12**

Setup environment (jalankan dari folder `submission`):
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Menjalankan notebook (Jupyter tidak dimasukkan ke `requirements.txt` agar deployment Streamlit tetap ringan):
```
pip install notebook
jupyter notebook notebook.ipynb
```
Pilih **Run > Restart Kernel and Run All Cells**. Notebook menghasilkan `model/dropout_pipeline.joblib`, `model/config.json`, `data_dashboard.csv`, `faktor_dropout.csv`, dan `enrolled_priority.csv`. Dashboard memakai Looker Studio sehingga tidak ada kredensial Metabase.

Struktur folder:
```
submission
├── model/                       # pipeline terlatih, konfigurasi, ringkasan angka
├── data.csv
├── data_dashboard.csv           # sumber data dashboard
├── faktor_dropout.csv           # sumber chart faktor dropout (format panjang)
├── enrolled_priority.csv        # daftar prioritas mahasiswa Enrolled
├── notebook.ipynb
├── app.py
├── requirements.txt
├── README.md
└── <username_dicoding>-dashboard.png
```

## Business Dashboard
Dashboard dibuat dengan **Looker Studio** untuk memantau performa mahasiswa dan faktor yang berkaitan dengan dropout.

Link dashboard: **https://datastudio.google.com/reporting/e71690dc-75f8-4922-84d4-80a5b950d8aa** (akses: *Anyone with the link can view*)

![Dashboard](<khoesan_dicoding>-dashboard-1.png)(<khoesan_dicoding>-dashboard-2.png)(<khoesan_dicoding>-dashboard-3.png)(<khoesan_dicoding>-dashboard-4.png)

**Definisi penting**
- **Dropout rate** = Dropout / (Dropout + Graduate) = **39.1%** dari 3630 mahasiswa berstatus akhir. Mahasiswa *Enrolled* (794) tidak dihitung karena belum punya hasil akhir. Jika memakai seluruh 4424 mahasiswa sebagai penyebut, angkanya 32.1%.
- **Tingkat risiko** hanya diberikan kepada mahasiswa *Enrolled* (skor out-of-sample dari model): **Rendah** < 0.25, **Sedang** 0.25 sampai < 0.70, **Tinggi** >= 0.70. Aturan ini sama dengan prototype Streamlit.

**Halaman dan isinya**
| Halaman | Komponen | Insight utama |
|---|---|---|
| 1. Ringkasan | KPI (total mahasiswa, jumlah Dropout, dropout rate, jumlah Enrolled), donut komposisi status, bar dropout rate per program studi (17 program, dengan n), bar dropout rate menurut faktor | Dropout rate 39.1%; sangat bervariasi antar program (Nursing 17.7% hingga Informatics Engineering 86.8% pada program n >= 100) |
| 2. Performa akademik | Rata-rata MK lulus dan nilai per semester menurut status; dropout rate menurut approval rate dan jumlah MK lulus semester 2 | Mahasiswa Dropout rata-rata lulus 1.9 MK di semester 2 (Graduate 6.2); dari 802 mahasiswa tanpa MK lulus di semester 2, 90.6% dropout |
| 3. Finansial dan demografi | Dropout rate menurut status biaya, debitur, beasiswa, kelompok usia, gender, perantau, jam kuliah, status pernikahan | Biaya menunggak 94.0% vs lunas 30.7%; debitur 75.5% vs 34.5%; beasiswa 13.8% vs 48.4%; usia 26-30 tahun 70.2% vs usia <=19 tahun 25.2% |
| 4. Monitoring risiko | KPI Enrolled berisiko, donut tingkat risiko, risiko per program studi, tabel prioritas intervensi (urut skor tertinggi) | Dari 794 mahasiswa Enrolled: 309 risiko tinggi, 313 sedang, 172 rendah |

Filter interaktif (berlaku di semua halaman): program studi, gender, kelompok usia, dan status beasiswa.

## Menjalankan Sistem Machine Learning
Prototype Streamlit meminta 12 isian yang **sama persis** dengan `MODEL_FEATURES` di notebook (program studi, status biaya, tunggakan, beasiswa, usia, nilai masuk, serta MK diambil/lulus dan nilai rata-rata semester 1 dan 2), lalu menampilkan probabilitas dropout dan tingkat risiko.

Menjalankan secara lokal:
```
pip install -r requirements.txt
streamlit run app.py
```

Link prototype (Streamlit Community Cloud): **https://permasalahan-edutech-fnvqfftcgycp58gr8ejjm7.streamlit.app/**

Langkah deployment ke Streamlit Community Cloud:
1. Unggah folder proyek ke repositori GitHub publik. Pastikan `app.py`, `requirements.txt`, dan folder `model/` (berisi `dropout_pipeline.joblib` dan `config.json`) ikut ter-commit.
2. Buka [share.streamlit.io](https://share.streamlit.io), klik **New app**, lalu pilih repositori, branch `main`, dan main file path `app.py`.
3. Pada **Advanced settings**, pilih Python **3.12**, lalu klik **Deploy**.
4. Setelah berhasil, uji tautan dari jendela penyamaran dan buka kembali sebelum submission agar aplikasi tidak dalam kondisi sleep.

Model dan `requirements.txt` dibuat dari lingkungan yang sama. Jika Anda mengganti versi library, jalankan ulang notebook (sel terakhir menulis ulang `requirements.txt`) lalu commit ulang folder `model/`.

## Model Machine Learning
**Model terpilih: Logistic Regression** dalam satu `Pipeline` (StandardScaler + One-Hot Encoding + model), disimpan di `model/dropout_pipeline.joblib`. Model dilatih hanya pada mahasiswa berstatus Dropout atau Graduate (2904 data latih, 726 data uji).

**Perbandingan kandidat** (5-fold stratified CV pada data latih, metrik PR-AUC kelas Dropout):

| Model | PR-AUC CV (mean +/- std) |
|---|---|
| HistGradientBoosting | 0.948 +/- 0.010 |
| Logistic Regression | 0.946 +/- 0.006 |
| Random Forest | 0.945 +/- 0.009 |

Selisih antar model jauh lebih kecil daripada simpangan baku antar fold sehingga performanya setara. Dengan aturan *one-standard-error*, dipilih model paling sederhana dan mudah dijelaskan, yaitu Logistic Regression.

**Ambang keputusan** dipilih dari prediksi out-of-fold data latih (bukan data uji): **0.25** (memaksimalkan F2, menekankan recall) sebagai batas berisiko, dan **0.70** (precision out-of-fold >= 0.95) sebagai batas risiko tinggi.

**Hasil pada data uji asli** (n = 726, 284 Dropout, ambang 0.25):

| Metrik (kelas Dropout) | Nilai |
|---|---|
| Recall | 0.968 |
| Precision | 0.739 |
| F1 | 0.838 |
| ROC-AUC | 0.976 |
| PR-AUC | 0.974 |

Confusion matrix: TP 275, FN 9, FP 97, TN 345.

**Arti bagi institusi:** model menemukan sekitar 97 dari 100 mahasiswa yang benar-benar dropout (hanya 9 terlewat), dan sekitar 7 dari 10 mahasiswa yang ditandai berisiko memang dropout. Mahasiswa yang ditandai tetapi akhirnya lulus (97 pada data uji) menerima pendampingan yang mungkin tidak terlalu dibutuhkan; ini dianggap lebih dapat diterima daripada melewatkan mahasiswa yang akan dropout. Skor dipakai sebagai **daftar prioritas bimbingan**, bukan keputusan otomatis.

**Fitur yang paling berkontribusi** (permutation importance): `Curricular_units_2nd_sem_approved`, `Curricular_units_1st_sem_approved`, dan `Curricular_units_2nd_sem_enrolled`. Fitur finansial `Tuition_fees_up_to_date` berada di peringkat 5 dari 12 fitur.

**Titik waktu penggunaan:** akhir tahun pertama, saat data mata kuliah dan nilai semester 1 dan 2 sudah tersedia.

**Prediksi mahasiswa Enrolled** (tidak ikut pelatihan): dari 794 mahasiswa, **309 berisiko tinggi, 313 sedang, dan 172 rendah**. Daftar lengkap terurut skor ada di `enrolled_priority.csv`.

**Batasan:** data uji berukuran 726 sehingga metrik memiliki ketidakpastian; model disimpan sama persis dengan yang dievaluasi (tidak dilatih ulang pada seluruh data); mahasiswa Enrolled rata-rata berprofil di antara Graduate dan Dropout (rata-rata 4.1 MK lulus di semester 2) sehingga banyak yang mendapat skor menengah-tinggi dan hasilnya belum dapat divalidasi sebelum status akhir mereka diketahui; model perlu dievaluasi ulang setiap tahun.

## Conclusion
1. **Tingkat dropout:** dari 4424 mahasiswa, 1421 dropout. Dropout rate adalah **39.1%** dari 3630 mahasiswa berstatus akhir (32.1% jika Enrolled ikut dihitung). Artinya hampir 4 dari 10 mahasiswa yang sudah selesai proses studinya tidak lulus.
2. **Faktor yang berkaitan dengan dropout:**
   - *Akademik:* mahasiswa Dropout rata-rata lulus 1.9 MK di semester 2 (Graduate 6.2); korelasi dengan dropout paling kuat untuk MK lulus semester 2 (r = -0.65) dan nilai semester 2 (r = -0.61).
   - *Finansial:* biaya menunggak 94.0% dropout (n = 486) vs 30.7% yang lunas; debitur 75.5% vs 34.5%; penerima beasiswa 13.8% vs 48.4% (semua signifikan pada chi-square).
   - *Demografi dan program:* usia 26-30 tahun 70.2% vs usia <=19 tahun 25.2%; laki-laki 56.1% vs perempuan 30.2%; program Informatics Engineering 86.8% (n = 106), Equinculture 65.0% (n = 120), dan Management (evening) 63.6% (n = 214) jauh di atas Nursing 17.7% (n = 666).
   - Fitur makroekonomi hampir tidak berkaitan (|r| maksimum 0.05).
3. **Monitoring berkala:** dashboard Looker Studio (4 halaman) menampilkan dropout rate, faktor akademik, finansial, demografi, dan tingkat risiko mahasiswa aktif untuk ditinjau setiap semester.
4. **Identifikasi dini:** model Logistic Regression mendeteksi 96.8% mahasiswa dropout pada data uji (precision 73.9%, PR-AUC 0.974) menggunakan data akhir tahun pertama. Pada 794 mahasiswa Enrolled, 309 berisiko tinggi dan 313 berisiko sedang sehingga dapat dijadikan daftar prioritas bimbingan lewat prototype Streamlit.

### Rekomendasi Action Items
- **[Temuan: 802 mahasiswa tanpa MK lulus di semester 2, 90.6% dropout; model menandai 309 mahasiswa Enrolled berisiko tinggi]** Jalankan skrining dengan prototype/`enrolled_priority.csv` di akhir tahun pertama. Dosen wali menghubungi mahasiswa berisiko tinggi dalam 2 minggu dan menyusun rencana studi. Indikator: 100% mahasiswa risiko tinggi terhubung dalam 2 minggu, dan dropout rate kelompok ini pada semester berikutnya dibandingkan dengan baseline 90.6% pada mahasiswa tanpa MK lulus.
- **[Temuan: biaya menunggak 94.0% dropout (n = 486), debitur 75.5%]** Bagian keuangan menawarkan cicilan atau keringanan kepada mahasiswa yang menunggak sebelum akhir semester. Indikator: dropout rate mahasiswa menunggak turun dari baseline 94.0% (target misalnya di bawah 80% dalam 2 semester).
- **[Temuan: penerima beasiswa 13.8% dropout vs 48.4% non-beasiswa]** Kemahasiswaan memprioritaskan beasiswa atau bantuan biaya untuk mahasiswa berisiko sedang-tinggi yang bermasalah finansial. Indikator: jumlah mahasiswa berisiko yang menerima bantuan dan perubahan dropout rate mereka.
- **[Temuan: Informatics Engineering 86.8%, Equinculture 65.0%, Management (evening) 63.6%]** Ketua program studi tersebut mengevaluasi beban mata kuliah semester 1 dan 2 serta menyediakan kelas remedial dan tutor sebaya. Indikator: persentase MK lulus semester 2 naik dan dropout rate program turun per angkatan.
- **[Temuan: pendaftar usia 26-30 tahun 70.2% dan >30 tahun 61.4% dropout; kelas malam lebih tinggi dari kelas siang]** Biro akademik menyediakan jadwal fleksibel/hybrid dan mentor untuk mahasiswa dewasa. Indikator: dropout rate kelompok usia >= 23 tahun per semester.
- **[Temuan: model dievaluasi pada 726 data uji dan Enrolled belum punya status akhir]** Tim data mengevaluasi ulang model setiap tahun dengan menambahkan mahasiswa Enrolled yang sudah berstatus akhir. Indikator: recall Dropout tetap >= 0.90 pada data baru.
