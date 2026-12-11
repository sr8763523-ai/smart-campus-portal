import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="Smart Campus AI Portal", layout="wide")

st.title("🎓 Smart College Campus & AI Admission Portal")
st.write("एडमिशन से पहले जानें हर कैंपस के कोर्सेज, फैकल्टी की क्वालिफिकेशन और फीस का पूरा सच (Hidden Fees सहित)।")

# डेटा लोड करना
courses_df = pd.read_csv("courses_fees.csv")
faculty_df = pd.read_csv("faculty.csv")

# साइडबार में कैंपस चुनें
st.sidebar.header("🔍 अपना कैंपस चुनें")
selected_campus = st.sidebar.selectbox("कैंपस (Campus):", courses_df["Campus"].unique())

filtered_courses = courses_df[courses_df["Campus"] == selected_campus]
filtered_faculty = faculty_df[faculty_df["Campus"] == selected_campus]

# वेबसाइट को 3 टैब्स में बांटना
tab1, tab2, tab3 = st.tabs(["📚 कोर्सेज और फीस", "🎯 ML कोर्स रेकमेंडर", "🤖 AI कैंपस चैटबॉट"])

# --- टैब 1: कोर्सेज, फीस और फैकल्टी ---
with tab1:
    st.header(f"📍 {selected_campus}")
    st.subheader("💰 कोर्सेज और 1 साल की असली फीस (Hidden Fees सहित)")
    for index, row in filtered_courses.iterrows():
        with st.expander(f"📘 {row['Course']} ({row['Duration']}) — कुल 1 साल की फीस: ₹{row['Total_Exact_Fee_1Yr']}"):
            col1, col2, col3 = st.columns(3)
            col1.metric("ट्यूशन फीस (1 साल)", f"₹{row['Tuition_Fee_1Yr']}")
            col2.metric("एग्जाम और लैब फीस", f"₹{row['Exam_And_Lab_Fee']}")
            col3.metric("कुल असली फीस", f"₹{row['Total_Exact_Fee_1Yr']}")
            st.warning(f"**अतिरिक्त / हिडन चार्जेस:** {row['Hidden_Charges_Details']}")

    st.subheader("👨‍🏫 इस कैंपस में पढ़ाने वाले टीचर्स (Faculty & Qualification)")
    st.dataframe(
        filtered_faculty[["Faculty_Name", "Course", "Subject_Taught", "Qualification", "Experience"]],
        use_container_width=True,
        hide_index=True
    )

# --- टैब 2: Machine Learning (TF-IDF + Cosine Similarity) कोर्स सुझाव ---
with tab2:
    st.header("🎯 Machine Learning Course & Budget Recommender")
    st.write("अपना सालाना बजट और पसंदीदा विषय बताएं—हमारा ML मॉडल आपके लिए बेस्ट कोर्स ढूंढेगा।")
    
    user_budget = st.slider("आपका अधिकतम सालाना बजट (₹):", min_value=10000, max_value=200000, value=50000, step=5000)
    user_interest = st.text_input("आपकी रुचि किस विषय में है? (जैसे: Computer, AI, Maths, Coding, Science, Commerce):")
    
    if st.button("ML से बेस्ट कोर्स खोजें"):
        budget_courses = filtered_courses[filtered_courses["Total_Exact_Fee_1Yr"] <= user_budget].copy()
        if budget_courses.empty:
            st.error("इस बजट में इस कैंपस में कोई कोर्स उपलब्ध नहीं है। कृपया बजट थोड़ा बढ़ाएं।")
        else:
            course_texts = []
            for idx, r in budget_courses.iterrows():
                subs = " ".join(filtered_faculty[filtered_faculty["Course"] == r["Course"]]["Subject_Taught"].astype(str))
                course_texts.append(f"{r['Course']} {subs}")
            
            if user_interest.strip():
                vectorizer = TfidfVectorizer()
                vectors = vectorizer.fit_transform(course_texts + [user_interest])
                scores = cosine_similarity(vectors[-1], vectors[:-1]).flatten()
                budget_courses["Match_Score"] = (scores * 100).round(1)
                budget_courses = budget_courses.sort_values(by="Match_Score", ascending=False)
                st.success("✅ Machine Learning एनालिसिस के आधार पर आपके लिए सबसे उपयुक्त कोर्सेज:")
                for _, r in budget_courses.iterrows():
                    st.info(f"**{r['Course']}** | कुल फीस: ₹{r['Total_Exact_Fee_1Yr']} | **AI मैच स्कोर: {r['Match_Score']}%**")
            else:
                st.success("✅ आपके बजट के अंदर उपलब्ध कोर्सेज:")
                for _, r in budget_courses.iterrows():
                    st.info(f"**{r['Course']}** | कुल 1 साल की फीस: ₹{r['Total_Exact_Fee_1Yr']}")

# --- टैब 3: AI Smart Campus Chatbot (Hinglish + Hindi + English NLP) ---
with tab3:
    st.header("🤖 AI Smart Campus Assistant")
    st.write("कैंपस, कोर्स की असली फीस, हिडन चार्जेस या टीचर्स के बारे में कुछ भी पूछें (हिंदी या Hinglish में)!")
    
    # डेटाबेस में Hindi + English + Hinglish कीवर्ड्स जोड़ना ताकि हर तरह का सवाल समझ आए
    knowledge_base = []
    for _, r in courses_df.iterrows():
        knowledge_base.append(
            f"Campus {r['Campus']} mein {r['Course']} ({r['Duration']}) ki tuition fee fees ₹{r['Tuition_Fee_1Yr']} hai, exam lab fee ₹{r['Exam_And_Lab_Fee']} hai, aur total kul 1 saal ki asli fees ₹{r['Total_Exact_Fee_1Yr']} hai. Hidden charges extra fee: {r['Hidden_Charges_Details']}."
        )
    for _, r in faculty_df.iterrows():
        knowledge_base.append(
            f"{r['Campus']} mein {r['Course']} course ke teacher faculty professor {r['Faculty_Name']} ({r['Qualification']}) hain jo '{r['Subject_Taught']}' subject padhate hain."
        )

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "नमस्ते! मैं आपका Smart Campus AI Assistant हूँ। आप मुझसे Hinglish या हिंदी में पूछ सकते हैं—जैसे: 'BCA ki fees kitni hai?' या 'AI kaun padhata hai?'"}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_query = st.chat_input("अपना सवाल लिखें (जैसे: BCA ki fees kitni hai? या Monika mam kya padhati hain?)...")
    if user_query:
        st.session_state.messages.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.write(user_query)

        # NLP (TF-IDF Cosine Similarity) से सबसे सटीक जवाब ढूंढना
        vec = TfidfVectorizer()
        tfidf_matrix = vec.fit_transform(knowledge_base + [user_query])
        sim_scores = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
        
        top_indices = sim_scores.argsort()[-3:][::-1]
        best_answers = [knowledge_base[i] for i in top_indices if sim_scores[i] > 0.01]
        
        if best_answers:
            reply = "आपके सवाल से जुड़ी सटीक जानकारी यह है:\n\n" + "\n\n".join([f"• {ans}" for ans in best_answers])
        else:
            reply = "क्षमा करें, मुझे डेटाबेस में इससे जुड़ी सीधी जानकारी नहीं मिली। कृपया कोर्स का नाम (जैसे BCA), 'fees', या टीचर का नाम लिखकर पूछें।"

        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.write(reply)
