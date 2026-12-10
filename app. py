import streamlit as st
import pandas as pd

st.set_page_config(page_title="Smart Campus Admission Portal", layout="wide")

st.title("🎓 Smart College Campus & Admission Portal")
st.write("एडमिशन से पहले जानें हर कैंपस के कोर्सेज, फैकल्टी की क्वालिफिकेशन और फीस का पूरा सच (Hidden Fees सहित)।")

courses_df = pd.read_csv("courses_fees.csv")
faculty_df = pd.read_csv("faculty.csv")

st.sidebar.header("🔍 अपना कैंपस चुनें")
selected_campus = st.sidebar.selectbox("कैंपस (Campus):", courses_df["Campus"].unique())

filtered_courses = courses_df[courses_df["Campus"] == selected_campus]
filtered_faculty = faculty_df[faculty_df["Campus"] == selected_campus]

st.header(f"📍 {selected_campus}")

st.subheader("💰 कोर्सेज और 1 साल की असली फीस (Hidden Fees सहित)")
for index, row in filtered_courses.iterrows():
    with st.expander(f"📘 {row['Course']} ({row['Duration']}) — कुल 1 साल की फीस: ₹{row['Total_Exact_Fee_1Yr']}"):
        col1, col2, col3 = st.columns(3)
        col1.metric("ट्यूशन फीस (1 साल)", f"₹{row['Tuition_Fee_1Yr']}")
        col2.metric("एग्जाम और लैब फीस", f"₹{row['Exam_And_Lab_Fee']}")
        col3.metric("कुल असली फीस", f"₹{row['Total_Exact_Fee_1Yr']}")
        st.warning(f"**अतिरिक्त / हिडन चार्जेस (जो अक्सर नहीं बताए जाते):** {row['Hidden_Charges_Details']}")

st.subheader("👨‍🏫 इस कैंपस में पढ़ाने वाले टीचर्स (Faculty & Qualification)")
st.dataframe(
    filtered_faculty[["Faculty_Name", "Course", "Subject_Taught", "Qualification", "Experience"]],
    use_container_width=True,
    hide_index=True
)
