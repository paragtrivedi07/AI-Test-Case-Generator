import streamlit as st
import requests
import pandas as pd
import re
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI Test Case Generator By Parag",
    page_icon="🧪",
    layout="wide"
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
.main {
    padding-top: 1rem;
}
.title {
    text-align:center;
    font-size:48px;
    font-weight:bold;
    color:#2563EB;
}
.subtitle {
    text-align:center;
    color:gray;
    font-size:18px;
    margin-bottom:5px;
}
.author {
    text-align:center;
    color:#10B981;
    font-size:16px;
    font-weight:bold;
    margin-bottom:30px;
}
.footer {
    text-align:center;
    color:gray;
    margin-top:40px;
    padding:20px;
}
.stButton > button {
    width:100%;
    height:55px;
    font-size:18px;
    font-weight:bold;
    border-radius:12px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Header
# -----------------------------
st.markdown('<div class="title">AI Test Case Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Generate QA Test Cases using Local AI Models</div>', unsafe_allow_html=True)
st.markdown('<div class="author">Founded by Parag Trivedi</div>', unsafe_allow_html=True)

# -----------------------------
# Session State
# -----------------------------
if "result" not in st.session_state:
    st.session_state.result = ""

if "requirement" not in st.session_state:
    st.session_state.requirement = ""

if "acceptance_criteria" not in st.session_state:
    st.session_state.acceptance_criteria = ""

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
# Parser
# -----------------------------
def parse_test_cases(text):
    test_cases = []

    blocks = re.split(r"Test Case ID[:\s]*", text)

    for block in blocks[1:]:
        lines = block.strip().split("\n")

        tc_id = lines[0].strip() if lines else ""
        scenario = ""
        priority = ""
        preconditions = ""
        steps = ""
        expected = ""

        for line in lines:
            if "Test Scenario" in line:
                scenario = line.replace("Test Scenario:", "").strip()
            elif "Priority" in line:
                priority = line.replace("Priority:", "").strip()
            elif "Preconditions" in line:
                preconditions = line.replace("Preconditions:", "").strip()
            elif "Test Steps" in line:
                steps = line.replace("Test Steps:", "").strip()
            elif "Expected Result" in line:
                expected = line.replace("Expected Result:", "").strip()

        test_cases.append({
            "Test Case ID": tc_id,
            "Scenario": scenario,
            "Priority": priority,
            "Preconditions": preconditions,
            "Steps": steps,
            "Expected Result": expected
        })

    return pd.DataFrame(test_cases)

# -----------------------------
# Layout
# -----------------------------
left, right = st.columns([1, 2])

with left:
    st.subheader("⚙️ Configuration")

    test_type = st.selectbox(
        "Test Type",
        ["Functional", "API", "UI", "Regression", "Security", "Performance"]
    )

    model_name = st.selectbox(
        "AI Model",
        ["qwen2.5:3b", "llama3.2", "mistral"]
    )

    test_case_count = st.slider(
        "Number of Test Cases",
        min_value=5,
        max_value=50,
        value=10
    )

    export_type = st.selectbox(
        "Export Format",
        ["Standard", "Jira", "Xray"]
    )

with right:
    st.subheader("📋 Requirement Details")

    requirement = st.text_area(
    "User Story / Requirement",
    height=180,
    key="requirement"
)

acceptance_criteria = st.text_area(
    "Acceptance Criteria",
    height=120,
    key="acceptance_criteria"
)

# -----------------------------
# Metrics
# -----------------------------
st.markdown("---")

m1, m2, m3 = st.columns(3)

with m1:
    st.metric("AI Model", model_name)

with m2:
    st.metric("Test Type", test_type)

with m3:
    st.metric("Test Cases", test_case_count)

st.markdown("---")

# -----------------------------
# Upload Requirement Document
# -----------------------------

uploaded_file = st.file_uploader(
    "Upload Requirement Document",
    type=["pdf", "docx", "txt"]
)

# -----------------------------
# Action Buttons
# -----------------------------

b1, b2 = st.columns(2)

with b1:
    generate_clicked = st.button(
        "🚀 Generate Test Cases"
    )

with b2:
    clear_clicked = st.button(
        "🆕 New Chat"
    )

# -----------------------------
# Clear Everything
# -----------------------------

if clear_clicked:

    st.session_state.result = ""

    st.session_state.requirement = ""

    st.session_state.acceptance_criteria = ""

    st.rerun()

# -----------------------------
# Generate
# -----------------------------

if generate_clicked:

    document_text = read_uploaded_file(uploaded_file)

    if not requirement and not document_text:

        st.warning(
            "Please enter a requirement or upload a document."
        )

    else:

        prompt = f"""
You are a Senior QA Lead.

Generate exactly {test_case_count} detailed {test_type} test cases.

Requirement:
{requirement}

Acceptance Criteria:
{acceptance_criteria}

Uploaded Document:
{document_text}

For EACH test case provide:

Test Case ID:
Test Scenario:
Priority:
Preconditions:
Test Steps:
Expected Result:

Generate:
- Positive Cases
- Negative Cases
- Boundary Cases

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

                    st.session_state.result = (
                        response.json()
                        .get("response", "")
                    )

                else:

                    st.error(
                        f"Ollama Error: {response.text}"
                    )

            except Exception as e:

                st.error(
                    f"Connection Error: {e}"
                )

                st.info(
                    "Make sure Ollama is running: ollama serve"
                )

# -----------------------------
# Results
# -----------------------------
if st.session_state.result:

    st.success("✅ Test Cases Generated Successfully")

    st.subheader("📑 Generated Test Cases")

    st.text_area("", st.session_state.result, height=500)

    csv_data = parse_test_cases(st.session_state.result)

    if not csv_data.empty:
        st.subheader("📊 Structured Test Cases")
        st.dataframe(csv_data, use_container_width=True)
    else:
        csv_data = pd.DataFrame({
            "Generated_Test_Cases": [st.session_state.result]
        })

    st.subheader("📤 Export Test Cases")

    csv = csv_data.to_csv(index=False).encode("utf-8")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        csv_data.to_excel(
            writer,
            index=False,
            sheet_name="TestCases"
        )

    doc = Document()
    doc.add_heading("Generated Test Cases", level=1)
    doc.add_paragraph(st.session_state.result)

    doc_buffer = BytesIO()
    doc.save(doc_buffer)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.download_button(
            "📥 Download CSV",
            csv,
            "test_cases.csv",
            "text/csv"
        )

    with c2:
        st.download_button(
            "📄 Download TXT",
            st.session_state.result,
            "test_cases.txt",
            "text/plain"
        )

    with c3:
        st.download_button(
            "📊 Download Excel",
            excel_buffer.getvalue(),
            "test_cases.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    with c4:
        st.download_button(
            "📝 Download DOCX",
            doc_buffer.getvalue(),
            "test_cases.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

# -----------------------------
# Footer
# -----------------------------
st.markdown("""
<div class="footer">
AI Test Case Generator v3.0<br>
Founded by Parag Trivedi<br>
Powered by Ollama + Local AI Models
</div>
""", unsafe_allow_html=True)
