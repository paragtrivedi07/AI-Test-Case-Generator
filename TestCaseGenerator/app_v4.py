import streamlit as st
import requests
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="PT AI Test Case Generator",
    page_icon="🧪",
    layout="wide"
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
.title {
    font-size:42px;
    font-weight:bold;
    color:#2563EB;
}
.subtitle {
    color:gray;
    font-size:18px;
}
.footer {
    text-align:center;
    color:gray;
    margin-top:30px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Session State
# -----------------------------
if "result" not in st.session_state:
    st.session_state.result = ""

if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

# -----------------------------
# Logo Header
# -----------------------------
col_logo, col_text = st.columns([1,4])

with col_logo:
    try:
        st.image("logo.png", width=180)
    except:
        st.info("Place your logo image in project folder as logo.png")

with col_text:
    st.markdown('<div class="title">AI Test Case Generator</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Generate QA Test Cases using Local AI Models</div>', unsafe_allow_html=True)
    st.markdown("**Founded by Parag Trivedi**")

st.markdown("---")

# -----------------------------
# File Reader
# -----------------------------
def read_uploaded_file(uploaded_file):

    if uploaded_file is None:
        return ""

    try:

        if uploaded_file.name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8")

        elif uploaded_file.name.endswith(".pdf"):

            pdf = PdfReader(uploaded_file)

            text = ""

            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

            return text

        elif uploaded_file.name.endswith(".docx"):

            doc = Document(uploaded_file)

            text = ""

            for para in doc.paragraphs:
                text += para.text + "\n"

            return text

    except Exception as e:
        st.error(f"File Read Error: {e}")

    return ""

# -----------------------------
# Export Helper
# -----------------------------
def parse_test_cases(text):

    return pd.DataFrame({
        "Generated_Test_Cases": text.split("\n")
    })

# -----------------------------
# Main Layout
# -----------------------------
left, right = st.columns([1,2])

with left:

    st.subheader("⚙️ Configuration")

    test_type = st.selectbox(
        "Test Type",
        ["Functional","API","UI","Regression","Security","Performance"]
    )

    model_name = st.selectbox(
        "AI Model",
        ["qwen2.5:3b","llama3.2","mistral"]
    )

    test_case_count = st.slider(
        "Number of Test Cases",
        5,
        50,
        10
    )

    export_type = st.selectbox(
        "Export Format",
        ["Standard","Jira","Xray"]
    )

with right:

    st.subheader("📋 Requirement Details")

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

    b1,b2 = st.columns(2)

    with b1:
        generate_clicked = st.button(
            "🚀 Generate Test Cases",
            use_container_width=True
        )

    with b2:
        clear_clicked = st.button(
            "🆕 New Chat",
            use_container_width=True
        )

# -----------------------------
# New Chat
# -----------------------------
if clear_clicked:

    st.session_state.result = ""
    st.session_state.reset_counter += 1
    st.rerun()

# -----------------------------
# Metrics
# -----------------------------
st.markdown("---")

m1,m2,m3 = st.columns(3)

with m1:
    st.metric("AI Model", model_name)

with m2:
    st.metric("Test Type", test_type)

with m3:
    st.metric("Test Cases", test_case_count)

# -----------------------------
# Generate
# -----------------------------
if generate_clicked:

    document_text = read_uploaded_file(uploaded_file)

    if not requirement and not document_text:

        st.warning("Please enter a requirement or upload a document.")

    else:

        prompt = f"""
Generate exactly {test_case_count} {test_type} test cases.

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

Return only test cases.
"""

        with st.spinner("Generating Test Cases..."):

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

# -----------------------------
# Results
# -----------------------------
if st.session_state.result:

    st.success("✅ Test Cases Generated Successfully")

    st.text_area(
        "Generated Test Cases",
        st.session_state.result,
        height=500
    )

    export_df = parse_test_cases(
        st.session_state.result
    )

    st.dataframe(
        export_df,
        use_container_width=True
    )

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        export_df.to_excel(
            writer,
            index=False,
            sheet_name="TestCases"
        )

    doc = Document()
    doc.add_heading("Generated Test Cases", level=1)
    doc.add_paragraph(st.session_state.result)

    doc_buffer = BytesIO()
    doc.save(doc_buffer)

    c1,c2,c3,c4 = st.columns(4)

    with c1:
        st.download_button(
            "📥 CSV",
            csv_data,
            "test_cases.csv",
            "text/csv"
        )

    with c2:
        st.download_button(
            "📄 TXT",
            st.session_state.result,
            "test_cases.txt",
            "text/plain"
        )

    with c3:
        st.download_button(
            "📊 Excel",
            excel_buffer.getvalue(),
            "test_cases.xlsx"
        )

    with c4:
        st.download_button(
            "📝 DOCX",
            doc_buffer.getvalue(),
            "test_cases.docx"
        )

st.markdown("""
<div class="footer">
PT AI Test Case Generator v4.0<br>
Powered by Ollama + Qwen
</div>
""", unsafe_allow_html=True)
