
import streamlit as st
import requests
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

st.set_page_config(
    page_title="AI Test Case Generator v4.2",
    page_icon="🧪",
    layout="wide"
)

st.markdown("""
<style>
.stApp{
    background:#F4F7FC;
}
.main-title{
    text-align:center;
    font-size:38px;
    font-weight:700;
    color:#1E3A8A;
}
.sub-title{
    text-align:center;
    color:#64748B;
    margin-bottom:20px;
}
.card{
    background:white;
    padding:20px;
    border-radius:18px;
    border:1px solid #E5E7EB;
    box-shadow:0 4px 12px rgba(0,0,0,.06);
}
.result-card{
    background:#111827;
    color:#F9FAFB;
    padding:20px;
    border-radius:16px;
}
.footer{
    text-align:center;
    color:#6B7280;
    margin-top:30px;
}
div.stButton > button{
    height:52px;
    font-weight:700;
    border-radius:12px;
}
</style>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = ""

if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

try:
    st.image("logo.png", width=140)
except:
    pass

st.markdown('<div class="main-title">AI TEST CASE GENERATOR</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Generate Professional QA Test Cases using Ollama + Qwen</div>', unsafe_allow_html=True)

def read_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        if uploaded_file.name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8")
        elif uploaded_file.name.endswith(".pdf"):
            pdf = PdfReader(uploaded_file)
            return "\n".join([p.extract_text() or "" for p in pdf.pages])
        elif uploaded_file.name.endswith(".docx"):
            doc = Document(uploaded_file)
            return "\n".join([p.text for p in doc.paragraphs])
    except Exception as e:
        st.error(f"File Read Error: {e}")
    return ""

def parse_test_cases(text):
    return pd.DataFrame({"Generated_Test_Cases": text.split("\n")})

left,right = st.columns([1,2])

with left:
    st.markdown("### ⚙️ Configuration")
    test_type = st.selectbox("Test Type",["Functional","API","UI","Regression","Security","Performance"])
    model_name = st.selectbox("AI Model",["qwen2.5:3b","llama3.2","mistral"])
    test_case_count = st.slider("Number of Test Cases",5,50,10)
    export_type = st.selectbox("Export Format",["Standard","Jira","Xray"])

with right:
    st.markdown("### 📋 Requirement Details")

    requirement = st.text_area(
        "User Story / Requirement",
        height=180,
        key=f"req_{st.session_state.reset_counter}"
    )

    acceptance_criteria = st.text_area(
        "Acceptance Criteria",
        height=120,
        key=f"acc_{st.session_state.reset_counter}"
    )

    uploaded_file = st.file_uploader(
        "Upload Requirement Document",
        type=["pdf","docx","txt"],
        key=f"upload_{st.session_state.reset_counter}"
    )

b1,b2,b3 = st.columns(3)

with b1:
    generate_clicked = st.button("🚀 Generate Test Cases", use_container_width=True)

with b2:
    clear_clicked = st.button("🆕 New Chat", use_container_width=True)

with b3:
    copy_placeholder = st.button("📋 Copy Results", use_container_width=True)

if clear_clicked:
    st.session_state.result = ""
    st.session_state.reset_counter += 1
    st.rerun()

st.markdown("---")

m1,m2,m3 = st.columns(3)
m1.metric("🤖 AI Model", model_name)
m2.metric("🧪 Test Type", test_type)
m3.metric("📈 Test Cases", test_case_count)

if generate_clicked:
    document_text = read_uploaded_file(uploaded_file)

    if not requirement and not document_text:
        st.warning("Please enter a requirement or upload a document.")
    else:
        prompt = f"""
Generate exactly {test_case_count} detailed {test_type} test cases.

Requirement:
{requirement}

Acceptance Criteria:
{acceptance_criteria}

Document:
{document_text}

For each test case provide:
Test Case ID
Test Scenario
Priority
Preconditions
Test Steps
Expected Result
"""
        with st.spinner("🤖 Generating Test Cases..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": model_name,
                        "prompt": prompt,
                        "stream": False
                    },
                    timeout=300
                )
                if response.status_code == 200:
                    st.session_state.result = response.json().get("response","")
                else:
                    st.error(response.text)
            except Exception as e:
                st.error(str(e))

if st.session_state.result:

    st.markdown("## 📑 Generated Test Cases")

    st.code(st.session_state.result, language="text")

    export_df = parse_test_cases(st.session_state.result)

    st.markdown("## 📊 Export Preview")
    st.dataframe(export_df, use_container_width=True)

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer,index=False,sheet_name="TestCases")

    doc = Document()
    doc.add_heading("Generated Test Cases", level=1)
    doc.add_paragraph(st.session_state.result)

    doc_buffer = BytesIO()
    doc.save(doc_buffer)

    st.markdown("## 📥 Export Test Cases")

    c1,c2,c3,c4 = st.columns(4)

    with c1:
        st.download_button("📄 CSV", csv_data, "test_cases.csv")

    with c2:
        st.download_button("📊 Excel", excel_buffer.getvalue(), "test_cases.xlsx")

    with c3:
        st.download_button("📝 DOCX", doc_buffer.getvalue(), "test_cases.docx")

    with c4:
        st.download_button("📋 TXT", st.session_state.result, "test_cases.txt")

st.markdown("""
<div class="footer">
AI Test Case Generator v4.2<br>
<b>Founded by Parag Trivedi</b><br>
Powered by Ollama + Qwen
</div>
""", unsafe_allow_html=True)
