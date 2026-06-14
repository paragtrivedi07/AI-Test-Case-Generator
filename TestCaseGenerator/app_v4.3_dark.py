
import streamlit as st
import requests
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

st.set_page_config(
    page_title="PT AI Test Case Generator v4.3 Dark",
    page_icon="🧪",
    layout="wide"
)

st.markdown("""
<style>
.stApp{
    background:#0F172A;
    color:#F8FAFC;
}

.main-title{
    text-align:center;
    font-size:42px;
    font-weight:800;
    color:white;
    margin-top:10px;
}

.sub-title{
    text-align:center;
    color:#CBD5E1;
    margin-bottom:25px;
}

h1,h2,h3,label,p,span{
    color:#F8FAFC !important;
}

[data-testid="stMetric"]{
    background:#1E293B;
    padding:15px;
    border-radius:15px;
    border:1px solid #334155;
}

[data-baseweb="select"]{
    background:#1E293B !important;
    border-radius:12px;
}

.stTextArea textarea{
    background:#1E293B !important;
    color:white !important;
    border:1px solid #475569 !important;
}

.stTextInput input{
    background:#1E293B !important;
    color:white !important;
}

section[data-testid="stFileUploader"]{
    background:#1E293B;
    padding:15px;
    border-radius:12px;
}

div.stButton > button{
    height:55px;
    border-radius:12px;
    font-weight:700;
    border:none;
}

.result-box{
    background:#111827;
    border:1px solid #334155;
    border-radius:16px;
    padding:15px;
}

.footer{
    text-align:center;
    color:#CBD5E1;
    margin-top:30px;
}

hr{
border-color:#334155;
}
</style>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result = ""

if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

try:
    st.image("logo.png", width=180)
except:
    pass

st.markdown('<div class="main-title">PT AI TEST CASE GENERATOR</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Generate Professional QA Test Cases using Ollama + Qwen</div>', unsafe_allow_html=True)

def read_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        if uploaded_file.name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8")
        elif uploaded_file.name.endswith(".pdf"):
            pdf = PdfReader(uploaded_file)
            return "\\n".join([p.extract_text() or "" for p in pdf.pages])
        elif uploaded_file.name.endswith(".docx"):
            doc = Document(uploaded_file)
            return "\\n".join([p.text for p in doc.paragraphs])
    except Exception as e:
        st.error(f"File Read Error: {e}")
    return ""

def parse_test_cases(text):
    return pd.DataFrame({"Generated_Test_Cases": text.split("\\n")})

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
    st.button("📋 Copy Results", use_container_width=True)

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
"""
        with st.spinner("🤖 Generating Test Cases..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={"model": model_name,"prompt": prompt,"stream": False},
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
PT AI Test Case Generator v4.3 Dark<br>
Founded by Parag Trivedi<br>
Powered by Ollama + Qwen
</div>
""", unsafe_allow_html=True)
