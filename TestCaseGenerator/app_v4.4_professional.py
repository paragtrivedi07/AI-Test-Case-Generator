import streamlit as st
import requests
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

st.set_page_config(page_title="AI Test Case Generator v4.4", page_icon="🧪", layout="wide")

st.markdown("""
<style>
.stApp{background:#F4F7FC;}
.hero{
background:linear-gradient(135deg,#2563EB,#7C3AED);
padding:25px;border-radius:20px;text-align:center;color:white;margin-bottom:20px;
}
.card{
background:white;padding:20px;border-radius:20px;
box-shadow:0 4px 15px rgba(0,0,0,.08);margin-bottom:15px;
}
.metric-card{
background:white;padding:15px;border-radius:15px;text-align:center;
box-shadow:0 4px 12px rgba(0,0,0,.08);
}
.footer{text-align:center;color:#6B7280;margin-top:30px;}
div.stButton > button{height:52px;border-radius:12px;font-weight:700;}
</style>
""", unsafe_allow_html=True)

if "result" not in st.session_state:
    st.session_state.result=""
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter=0

try:
    st.image("logo.png", width=140)
except:
    pass

st.markdown("""
<div class="hero">
<h1>AI TEST CASE GENERATOR v4.4</h1>
<p>Generate Professional QA Test Cases using Ollama + Qwen</p>
</div>
""", unsafe_allow_html=True)

def read_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        if uploaded_file.name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8")
        elif uploaded_file.name.endswith(".pdf"):
            pdf=PdfReader(uploaded_file)
            return "\\n".join([p.extract_text() or "" for p in pdf.pages])
        elif uploaded_file.name.endswith(".docx"):
            doc=Document(uploaded_file)
            return "\\n".join([p.text for p in doc.paragraphs])
    except Exception as e:
        st.error(f"File Read Error: {e}")
    return ""

left,right=st.columns([1,2])

with left:
    st.markdown("### ⚙️ Configuration")
    test_type=st.selectbox("Test Type",["Functional","API","UI","Regression","Security","Performance"])
    model_name=st.selectbox("AI Model",["qwen2.5:3b","llama3.2","mistral"])
    test_case_count=st.slider("Number of Test Cases",5,50,10)
    export_type=st.selectbox("Export Format",["Standard","Jira","Xray"])

with right:
    st.markdown("### 📋 Requirement Details")
    requirement=st.text_area("User Story / Requirement",height=180,key=f"req_{st.session_state.reset_counter}")
    acceptance_criteria=st.text_area("Acceptance Criteria",height=120,key=f"acc_{st.session_state.reset_counter}")
    uploaded_file=st.file_uploader("Upload Requirement Document",type=["pdf","docx","txt"],key=f"upload_{st.session_state.reset_counter}")

c1,c2,c3=st.columns(3)
with c1:
    generate=st.button("🚀 Generate Test Cases",use_container_width=True)
with c2:
    new_chat=st.button("🆕 New Chat",use_container_width=True)
with c3:
    st.button("📋 Copy Results",use_container_width=True)

if new_chat:
    st.session_state.result=""
    st.session_state.reset_counter+=1
    st.rerun()

m1,m2,m3=st.columns(3)
m1.metric("🤖 Model",model_name)
m2.metric("🧪 Type",test_type)
m3.metric("📈 Cases",test_case_count)

if generate:
    document_text=read_uploaded_file(uploaded_file)
    prompt=f"""
Generate exactly {test_case_count} detailed {test_type} test cases.

Requirement:
{requirement}

Acceptance Criteria:
{acceptance_criteria}

Document:
{document_text}
"""
    response=requests.post("http://localhost:11434/api/generate",
        json={"model":model_name,"prompt":prompt,"stream":False},timeout=300)
    if response.status_code==200:
        st.session_state.result=response.json().get("response","")

if st.session_state.result:
    st.markdown("## 📑 Generated Test Cases")
    st.code(st.session_state.result)

    df=pd.DataFrame({"Generated_Test_Cases":st.session_state.result.split("\\n")})

    csv=df.to_csv(index=False).encode("utf-8")

    excel=BytesIO()
    with pd.ExcelWriter(excel,engine="openpyxl") as writer:
        df.to_excel(writer,index=False,sheet_name="TestCases")

    doc=Document()
    doc.add_heading("Generated Test Cases",0)
    doc.add_paragraph(st.session_state.result)
    doc_buf=BytesIO()
    doc.save(doc_buf)

    st.markdown("## 📥 Export Test Cases")
    d1,d2,d3,d4=st.columns(4)
    d1.download_button("CSV",csv,"test_cases.csv")
    d2.download_button("Excel",excel.getvalue(),"test_cases.xlsx")
    d3.download_button("DOCX",doc_buf.getvalue(),"test_cases.docx")
    d4.download_button("TXT",st.session_state.result,"test_cases.txt")

st.markdown('<div class="footer"><b>Founded by Parag Trivedi</b> | Powered by Ollama + Qwen</div>',unsafe_allow_html=True)
