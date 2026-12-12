import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Prediksi Risiko Dropout - Jaya Jaya Institut", page_icon="🎓", layout="wide")

COURSES = {
    33: "Biofuel Production Technologies", 171: "Animation and Multimedia Design",
    8014: "Social Service (evening)", 9003: "Agronomy", 9070: "Communication Design",
    9085: "Veterinary Nursing", 9119: "Informatics Engineering", 9130: "Equinculture",
    9147: "Management", 9238: "Social Service", 9254: "Tourism", 9500: "Nursing",
    9556: "Oral Hygiene", 9670: "Advertising and Marketing Management",
    9773: "Journalism and Communication", 9853: "Basic Education", 9991: "Management (evening)",
}


FEATURES = [
    "Course", "Tuition_fees_up_to_date", "Debtor", "Scholarship_holder", "Gender", "Displaced",
    "Age_at_enrollment", "Admission_grade", "Previous_qualification_grade",
    "Curricular_units_1st_sem_enrolled", "Curricular_units_1st_sem_approved", "Curricular_units_1st_sem_grade",
    "Curricular_units_2nd_sem_enrolled", "Curricular_units_2nd_sem_approved", "Curricular_units_2nd_sem_grade",
    "approval_rate_1st", "approval_rate_2nd"]


def train_fallback():
    """Dipakai jika model .joblib tidak kompatibel dengan versi library di server."""
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    df = pd.read_csv("data.csv", sep=";")
    for s in ["1st", "2nd"]:
        enr = df[f"Curricular_units_{s}_sem_enrolled"].replace(0, np.nan)
        df[f"approval_rate_{s}"] = (df[f"Curricular_units_{s}_sem_approved"] / enr).fillna(0)
    y = (df["Status"] == "Dropout").astype(int)
    num = [c for c in FEATURES if c != "Course"]
    pre = ColumnTransformer([("num", StandardScaler(), num),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), ["Course"])])
    pipe = Pipeline([("pre", pre), ("clf", GradientBoostingClassifier(
        n_estimators=300, learning_rate=0.05, max_depth=3, subsample=0.8, random_state=42))])
    return pipe.fit(df[FEATURES], y)


@st.cache_resource
def load_model():
    config = {"features": FEATURES, "threshold": 0.4}
    try:
        import joblib
        model = joblib.load("model/dropout_model.joblib")
        model.predict_proba(pd.DataFrame([dict.fromkeys(FEATURES, 0)]))  # cek kompatibilitas
    except Exception:
        model = train_fallback()
    return model, config


model, config = load_model()

st.title("🎓 Prediksi Risiko Dropout Mahasiswa")
st.caption("Prototype sistem deteksi dini untuk Jaya Jaya Institut. Isi data mahasiswa (akhir tahun pertama) lalu klik **Prediksi**.")

with st.sidebar:
    st.header("Pengaturan")
    threshold = st.slider("Threshold risiko tinggi", 0.1, 0.9, float(config["threshold"]), 0.05,
                          help="Mahasiswa dengan probabilitas ≥ threshold ditandai berisiko. Threshold lebih rendah = lebih sensitif.")

col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Profil")
    course = st.selectbox("Program studi", list(COURSES), format_func=lambda k: COURSES[k], index=list(COURSES).index(9500))
    age = st.number_input("Usia saat mendaftar", 16, 70, 20)
    gender = st.radio("Gender", [0, 1], format_func=lambda v: "Laki-laki" if v else "Perempuan", horizontal=True)
    displaced = st.radio("Mahasiswa perantau?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak", horizontal=True)
    admission = st.number_input("Nilai masuk (admission grade)", 90.0, 200.0, 127.0, 0.5)
    prev_grade = st.number_input("Nilai kualifikasi sebelumnya", 90.0, 200.0, 133.0, 0.5)
with col2:
    st.subheader("Keuangan")
    tuition = st.radio("Biaya kuliah lunas?", [1, 0], format_func=lambda v: "Lunas" if v else "Menunggak", horizontal=True)
    debtor = st.radio("Memiliki tunggakan/hutang?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak", horizontal=True)
    scholarship = st.radio("Penerima beasiswa?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak", horizontal=True)
with col3:
    st.subheader("Akademik")
    e1 = st.number_input("MK diambil - semester 1", 0, 30, 6)
    a1 = st.number_input("MK lulus - semester 1", 0, 30, 5)
    g1 = st.number_input("Rata-rata nilai - semester 1 (0-20)", 0.0, 20.0, 12.0, 0.1)
    e2 = st.number_input("MK diambil - semester 2", 0, 30, 6)
    a2 = st.number_input("MK lulus - semester 2", 0, 30, 5)
    g2 = st.number_input("Rata-rata nilai - semester 2 (0-20)", 0.0, 20.0, 12.0, 0.1)

if st.button("Prediksi", type="primary"):
    if a1 > e1 or a2 > e2:
        st.error("Jumlah mata kuliah lulus tidak boleh melebihi jumlah yang diambil.")
        st.stop()
    row = pd.DataFrame([{
        "Course": course, "Tuition_fees_up_to_date": tuition, "Debtor": debtor,
        "Scholarship_holder": scholarship, "Gender": gender, "Displaced": displaced,
        "Age_at_enrollment": age, "Admission_grade": admission, "Previous_qualification_grade": prev_grade,
        "Curricular_units_1st_sem_enrolled": e1, "Curricular_units_1st_sem_approved": a1,
        "Curricular_units_1st_sem_grade": g1,
        "Curricular_units_2nd_sem_enrolled": e2, "Curricular_units_2nd_sem_approved": a2,
        "Curricular_units_2nd_sem_grade": g2,
        "approval_rate_1st": a1 / e1 if e1 else 0.0,
        "approval_rate_2nd": a2 / e2 if e2 else 0.0,
    }])[config["features"]]
    prob = float(model.predict_proba(row)[0, 1])

    st.divider()
    m1, m2 = st.columns([1, 2])
    m1.metric("Probabilitas dropout", f"{prob:.1%}")
    m1.progress(min(prob, 1.0))
    if prob >= threshold:
        m2.error("⚠️ **Risiko TINGGI** — disarankan intervensi: konseling akademik, evaluasi beban studi, dan pengecekan kondisi finansial/beasiswa.")
    elif prob >= threshold * 0.6:
        m2.warning("🟡 **Risiko SEDANG** — pantau perkembangan semester berikutnya dan tawarkan bimbingan.")
    else:
        m2.success("✅ **Risiko RENDAH** — tidak perlu intervensi khusus, tetap pantau secara berkala.")
    st.caption("Prediksi bersifat probabilistik sebagai alat bantu keputusan, bukan penilaian final terhadap mahasiswa.")
