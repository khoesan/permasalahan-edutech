import json

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Student Dropout Early Warning", page_icon="🎓", layout="centered")

COURSE_OPTIONS = {
    "Biofuel Production Technologies": 33, "Animation and Multimedia Design": 171,
    "Social Service (evening)": 8014, "Agronomy": 9003, "Communication Design": 9070,
    "Veterinary Nursing": 9085, "Informatics Engineering": 9119, "Equinculture": 9130,
    "Management": 9147, "Social Service": 9238, "Tourism": 9254, "Nursing": 9500,
    "Oral Hygiene": 9556, "Advertising and Marketing Management": 9670,
    "Journalism and Communication": 9773, "Basic Education": 9853,
    "Management (evening)": 9991,
}
YES_NO = {"Ya": 1, "Tidak": 0}
PAID = {"Lunas": 1, "Menunggak": 0}


@st.cache_resource
def load_model():
    model = joblib.load("model/dropout_pipeline.joblib")
    with open("model/config.json") as f:
        config = json.load(f)
    return model, config


model, config = load_model()
THRESHOLD = config["threshold"]            # batas "berisiko" (sedang)
THRESHOLD_HIGH = config["threshold_high"]  # batas "risiko tinggi"

st.title("🎓 Student Dropout Early Warning")
st.caption(
    "Prototype deteksi dini risiko dropout untuk Jaya Jaya Institut. Gunakan **di akhir tahun pertama**, "
    "setelah data semester 1 dan 2 tersedia. Hasilnya adalah alat bantu prioritas bimbingan, bukan keputusan otomatis."
)

with st.form("student_form"):
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Profil dan keuangan")
        course = st.selectbox("Program studi", list(COURSE_OPTIONS), index=list(COURSE_OPTIONS).index("Nursing"))
        age = st.number_input("Usia saat mendaftar", 16, 70, 20)
        admission_grade = st.number_input("Nilai masuk (admission grade, 0-200)", 0.0, 200.0, 125.0, 0.5)
        tuition = st.selectbox("Status biaya kuliah", list(PAID))
        debtor = st.selectbox("Memiliki tunggakan/hutang?", list(YES_NO), index=1)
        scholarship = st.selectbox("Penerima beasiswa?", list(YES_NO), index=1)
    with col2:
        st.subheader("Performa akademik")
        s1_enrolled = st.number_input("MK diambil semester 1", 0, 30, 6)
        s1_approved = st.number_input("MK lulus semester 1", 0, 30, 5)
        s1_grade = st.number_input("Nilai rata-rata semester 1 (0-20)", 0.0, 20.0, 12.0, 0.1)
        s2_enrolled = st.number_input("MK diambil semester 2", 0, 30, 6)
        s2_approved = st.number_input("MK lulus semester 2", 0, 30, 5)
        s2_grade = st.number_input("Nilai rata-rata semester 2 (0-20)", 0.0, 20.0, 12.0, 0.1)
    submitted = st.form_submit_button("Prediksi risiko dropout", type="primary")

if submitted:
    if s1_approved > s1_enrolled or s2_approved > s2_enrolled:
        st.error("Jumlah mata kuliah lulus tidak boleh melebihi jumlah mata kuliah yang diambil.")
        st.stop()

    input_df = pd.DataFrame([{
        "Course": COURSE_OPTIONS[course],
        "Tuition_fees_up_to_date": PAID[tuition],
        "Debtor": YES_NO[debtor],
        "Scholarship_holder": YES_NO[scholarship],
        "Age_at_enrollment": age,
        "Admission_grade": admission_grade,
        "Curricular_units_1st_sem_enrolled": s1_enrolled,
        "Curricular_units_1st_sem_approved": s1_approved,
        "Curricular_units_1st_sem_grade": s1_grade,
        "Curricular_units_2nd_sem_enrolled": s2_enrolled,
        "Curricular_units_2nd_sem_approved": s2_approved,
        "Curricular_units_2nd_sem_grade": s2_grade,
    }])

    # Nama dan jumlah isian form harus sama dengan fitur yang dipakai saat pelatihan
    expected = list(model.feature_names_in_)
    missing, extra = set(expected) - set(input_df.columns), set(input_df.columns) - set(expected)
    if missing or extra:
        st.error(f"Fitur form tidak sesuai dengan model. Kurang: {missing}; berlebih: {extra}")
        st.stop()

    proba = float(model.predict_proba(input_df[expected])[0, 1])

    st.divider()
    c1, c2 = st.columns([1, 2])
    c1.metric("Probabilitas dropout", f"{proba:.1%}")
    c1.progress(min(proba, 1.0))
    if proba >= THRESHOLD_HIGH:
        c2.error("**Risiko TINGGI** - prioritaskan pendampingan: konseling akademik, tinjau beban studi, dan cek kondisi finansial/beasiswa.")
    elif proba >= THRESHOLD:
        c2.warning("**Risiko SEDANG** - pantau perkembangan semester berikutnya dan tawarkan bimbingan.")
    else:
        c2.success("**Risiko RENDAH** - tidak perlu intervensi khusus; tetap dipantau berkala.")
    st.caption(
        f"Aturan tingkat risiko (sama dengan dashboard): Rendah < {THRESHOLD:.2f} <= Sedang < {THRESHOLD_HIGH:.2f} <= Tinggi. "
        f"Model: {config['model']}."
    )
