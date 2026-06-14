import streamlit as st
import requests
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
from io import BytesIO

st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Test Case Generator")

# Session State
if "result" not in st.session_state:
    st.session_state.result = ""

# ----------------------------------
# Read Uploaded Files
# ----------------------------------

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

# ----------------------------------
# Requirement
# ----------------------------------

requirement = st.text_area(
    "Enter User Story / Requirement",
    height=200,
    placeholder="Example: User should be able to login using username and password."
)

# ----------------------------------
# Acceptance Criteria
# ----------------------------------

acceptance_criteria = st.text_area(
    "Acceptance Criteria",
    height=120,
    placeholder="""
Example:
1. User can login with valid credentials
2. Invalid credentials should show error
3. Locked users cannot login
"""
)

# ----------------------------------
# Test Type
# ----------------------------------

test_type = st.selectbox(
    "Select Test Type",
    [
        "Functional",
        "API",
        "UI",
        "Regression",
        "Security",
        "Performance"
    ]
)

# ----------------------------------
# Model Selection
# ----------------------------------

model_name = st.selectbox(
    "Select AI Model",
    [
        "qwen2.5:3b",
        "llama3.2",
        "mistral"
    ]
)

# ----------------------------------
# Number of Test Cases
# ----------------------------------

test_case_count = st.slider(
    "Number of Test Cases",
    min_value=5,
    max_value=50,
    value=10
)

# ----------------------------------
# Export Format
# ----------------------------------

export_type = st.selectbox(
    "Export Format",
    [
        "Standard",
        "Jira",
        "Xray"
    ]
)

# ----------------------------------
# Upload Requirement Document
# ----------------------------------

uploaded_file = st.file_uploader(
    "Upload Requirement Document (PDF / DOCX / TXT)",
    type=["pdf", "docx", "txt"]
)

# ----------------------------------
# Generate Button
# ----------------------------------

if st.button("Generate Test Cases"):

    document_text = read_uploaded_file(uploaded_file)

    if not requirement and not document_text:
        st.warning(
            "Please enter a requirement or upload a document."
        )

    else:

        prompt = f"""
You are a Senior QA Lead.

Generate exactly {test_case_count} detailed {test_type} test cases.

Export Format:
{export_type}

Requirement:
{requirement}

Acceptance Criteria:
{acceptance_criteria}

Uploaded Document Content:
{document_text}

For each test case provide:

Test Case ID:
Test Scenario:
Priority:
Preconditions:
Test Steps:
Expected Result:

Include:
- Positive Test Cases
- Negative Test Cases
- Boundary Test Cases

If export type is Jira or Xray,
generate Jira/Xray friendly test cases.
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

                st.session_state.result = response.json()["response"]

            except Exception as e:

                st.error(f"Error: {e}")

# ----------------------------------
# Display Results
# ----------------------------------

if st.session_state.result:

    st.success("✅ Test Cases Generated Successfully")

    st.text_area(
        "Generated Test Cases",
        st.session_state.result,
        height=600
    )

    # CSV

    csv_data = pd.DataFrame({
        "Generated_Test_Cases": [st.session_state.result]
    })

    csv = csv_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name="test_cases.csv",
        mime="text/csv"
    )

    # TXT

    st.download_button(
        label="📄 Download TXT",
        data=st.session_state.result,
        file_name="test_cases.txt",
        mime="text/plain"
    )

    # Excel

    excel_data = pd.DataFrame({
        "Generated_Test_Cases": [st.session_state.result]
    })

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        excel_data.to_excel(
            writer,
            index=False,
            sheet_name="TestCases"
        )

    st.download_button(
        label="📊 Download Excel",
        data=excel_buffer.getvalue(),
        file_name="test_cases.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
