# Proyek Akhir: Menyelesaikan Permasalahan Perusahaan Edutech

## Business Understanding
Jaya Jaya Institut adalah institusi pendidikan perguruan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni dengan reputasi baik. Meski demikian, institusi masih menghadapi tantangan besar: **tingginya jumlah mahasiswa yang tidak menyelesaikan pendidikan (dropout)**. Dropout berdampak pada reputasi institusi, efektivitas penggunaan sumber daya, serta masa depan mahasiswa itu sendiri. Institusi ingin mendeteksi mahasiswa yang berpotensi dropout **sedini mungkin** agar dapat diberikan bimbingan khusus.

### Permasalahan Bisnis
1. Berapa besar tingkat dropout dan program studi mana yang paling terdampak?
2. Faktor apa saja (akademik, finansial, demografis) yang berkaitan erat dengan dropout?
3. Bagaimana institusi dapat mengidentifikasi mahasiswa berisiko dropout secara dini dan memonitor performa mahasiswa secara berkelanjutan?

### Cakupan Proyek
- Analisis eksploratif data 4.424 mahasiswa (36 fitur + status akhir) untuk memahami pola dropout.
- Membuat **business dashboard** (Looker Studio) untuk memonitor performa dan risiko dropout.
- Membangun **model machine learning** klasifikasi biner (Dropout vs bukan Dropout) dan menyajikannya sebagai **prototype Streamlit** yang di-deploy ke Streamlit Community Cloud.
- Menyusun **rekomendasi action items** untuk institusi.

### Persiapan

Sumber data: [students' performance dataset - dicodingacademy](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance) (`data.csv`, 4.424 baris, 37 kolom, tanpa missing value).

Setup environment:
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```


Struktur folder:
```
submission
├── model/                     # model terlatih + konfigurasi
├── data.csv                   # data asli
├── data_dashboard.csv         # data olahan untuk dashboard
├── notebook.ipynb             # analisis, preprocessing, modeling, evaluasi
├── app.py                     # prototype Streamlit
├── requirements.txt
└── README.md
```

## Business Dashboard
Dashboard dibuat menggunakan **Looker Studio** dengan sumber data `data_dashboard.csv` (hasil dari `notebook.ipynb`).

Link dashboard: **https://datastudio.google.com/reporting/e71690dc-75f8-4922-84d4-80a5b950d8aa** (akses diatur ke *Anyone with the link can view*).

Isi dashboard:
- **Scorecard**: total mahasiswa, jumlah & persentase dropout, persentase lulus, rata-rata nilai.
- **Komposisi status** (Graduate / Dropout / Enrolled) - pie/donut chart.
- **Dropout rate per program studi** - bar chart (urut dari tertinggi).
- **Dropout rate berdasarkan status pembayaran, beasiswa, dan debitur** - bar chart.
- **Dropout rate per kelompok usia & gender**.
- **Performa akademik**: rata-rata MK lulus & nilai semester 1-2 per status.
- **Distribusi tingkat risiko** (`Risk_level`) untuk memonitor mahasiswa yang perlu intervensi.
- **Filter** (kontrol): program studi, gender, kelompok usia, status beasiswa.

Temuan utama dari data:
| Faktor | Dropout rate |
|---|---|
| Keseluruhan | 32,1% |
| Biaya kuliah **menunggak** vs lunas | 86,6% vs 24,7% |
| **Debitur** vs bukan debitur | 62,0% vs 28,3% |
| **Penerima beasiswa** vs non-beasiswa | 12,2% vs 38,7% |
| Laki-laki vs perempuan | 45,1% vs 25,1% |
| Usia daftar <=19 vs 26-30 tahun | 21,0% vs 59,8% |
| Program studi terendah (Nursing) vs tertinggi (Equinculture, n besar) | 15,4% vs 55,3% |

## Menjalankan Sistem Machine Learning
Prototype dibuat dengan Streamlit. Model: **Gradient Boosting** dengan 17 fitur ringkas (profil, finansial, performa akademik semester 1-2). Hasil evaluasi pada data uji: **ROC-AUC 0,93**, pada threshold 0,4 **recall dropout 0,84** dan **precision 0,81**.

Menjalankan secara lokal:
```
pip install -r requirements.txt
streamlit run app.py
```

Link prototype (Streamlit Community Cloud): **https://permasalahan-edutech-fnvqfftcgycp58gr8ejjm7.streamlit.app/**

Cara pemakaian: isi profil, kondisi keuangan, dan performa akademik mahasiswa, lalu klik **Prediksi**. Aplikasi menampilkan probabilitas dropout dan kategori risiko (rendah/sedang/tinggi) beserta saran tindak lanjut.

## Conclusion
- Sekitar **1 dari 3 mahasiswa (32,1%)** berstatus dropout.
- Faktor yang paling terkait dengan dropout adalah **performa akademik di tahun pertama** (jumlah mata kuliah lulus, approval rate, nilai - terutama semester 2) dan **kondisi finansial** (biaya kuliah menunggak, status debitur). Beasiswa berasosiasi dengan dropout rate yang jauh lebih rendah.
- Dropout lebih tinggi pada mahasiswa yang mendaftar di usia lebih tua (>23 tahun), laki-laki, dan pada program studi tertentu (mis. Equinculture, Informatics Engineering, Management (evening)).
- Model yang dibangun mampu mengidentifikasi mahasiswa berisiko dengan ROC-AUC 0,93 dan sudah dapat digunakan sejak **akhir tahun pertama**, sehingga institusi punya waktu untuk melakukan intervensi.
- Keterbatasan: temuan bersifat **asosiasi, bukan sebab-akibat**; model dilatih pada data historis satu institusi dan perlu dilatih ulang/dipantau secara berkala; hasil prediksi adalah alat bantu keputusan, bukan penilaian final.

### Rekomendasi Action Items
- **Sistem peringatan dini**: gunakan prototype ini di akhir semester 1 dan 2 untuk menandai mahasiswa berisiko tinggi, lalu tugaskan dosen wali/konselor untuk menindaklanjuti dalam 2 minggu.
- **Dukungan finansial**: tawarkan skema cicilan, keringanan, atau perluasan beasiswa bagi mahasiswa yang menunggak/berstatus debitur, karena kelompok ini memiliki dropout rate tertinggi.
- **Intervensi akademik semester awal**: sediakan kelas remedial, tutor sebaya, dan evaluasi beban SKS bagi mahasiswa dengan approval rate rendah atau banyak mata kuliah tidak lulus.
- **Perhatian khusus program studi berisiko**: lakukan evaluasi kurikulum dan metode pengajaran pada program studi dengan dropout rate tertinggi.
- **Layanan untuk mahasiswa dewasa/pekerja**: sediakan jadwal fleksibel (kelas malam/hybrid) dan mentoring karena dropout meningkat pada pendaftar usia lebih tua.
- **Monitoring berkelanjutan**: tinjau dashboard setiap semester, ukur penurunan dropout rate setelah intervensi, dan latih ulang model setiap tahun.
