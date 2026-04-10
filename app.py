import streamlit as st
import pdfplumber
import pytesseract
from PIL import Image
import pandas as pd
from anthropic import Anthropic

# ─────────────────────────────────────────────
# Claude Setup
# ─────────────────────────────────────────────
client = Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
VALID_USER = {"username": "admin", "password": "admin123"}

st.set_page_config(
    page_title="AI Invoice Extractor",
    page_icon="📄",
    layout="centered",
)

# ─────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ─────────────────────────────────────────────
# Extraction Functions
# ─────────────────────────────────────────────
def extract_from_pdf(file) -> str:
    text_parts = []
    with pdfplumber.open(file) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {i} ---\n{page_text}")
    return "\n\n".join(text_parts) if text_parts else "No text extracted."

def extract_from_image(file) -> str:
    image = Image.open(file)
    text = pytesseract.image_to_string(image)
    return text.strip() if text.strip() else "No text extracted."

def extract_from_excel(file) -> str:
    xl = pd.ExcelFile(file)
    parts = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        parts.append(f"--- Sheet: {sheet} ---\n{df.to_string(index=False)}")
    return "\n\n".join(parts)

# ─────────────────────────────────────────────
# Claude AI Extraction
# ─────────────────────────────────────────────
def extract_with_claude(text):
    prompt = f"""
You are an expert in invoice data extraction.

Extract the following fields:
- invoice_number
- invoice_date
- supplier_name
- consignee_name
- total_amount
- currency
- items (description, quantity, unit_price, total_value)

Return ONLY valid JSON.

Invoice Data:
{text}
"""

    response = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text

# ─────────────────────────────────────────────
# Login Page
# ─────────────────────────────────────────────
def show_login():
    st.markdown("<h1 style='text-align:center'>🔐 AI Invoice Extractor</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:gray;'>Login to continue</p>", unsafe_allow_html=True)
    st.markdown("---")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == VALID_USER["username"] and password == VALID_USER["password"]:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid credentials")

# ─────────────────────────────────────────────
# Main App
# ─────────────────────────────────────────────
def show_main_app():
    st.title("📄 AI Invoice Extractor")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    st.markdown("Upload PDF / Image / Excel invoice")

    uploaded_file = st.file_uploader(
        "Upload file",
        type=["pdf", "jpg", "jpeg", "png", "xlsx"]
    )

    if uploaded_file:
        file_type = uploaded_file.name.split(".")[-1].lower()

        if st.button("🔍 Extract & Analyze"):

            with st.spinner("Extracting text..."):
                if file_type == "pdf":
                    text = extract_from_pdf(uploaded_file)
                elif file_type in ["jpg", "jpeg", "png"]:
                    text = extract_from_image(uploaded_file)
                elif file_type == "xlsx":
                    text = extract_from_excel(uploaded_file)
                else:
                    st.error("Unsupported file")
                    return

            st.subheader("📋 Raw Extracted Text")
            st.text_area("", text, height=250)

            # AI Processing
            with st.spinner("🤖 AI is analyzing invoice..."):
                try:
                    ai_output = extract_with_claude(text)

                    st.subheader("🤖 AI Extracted Data")
                    st.text_area("", ai_output, height=300)

                except Exception as e:
                    st.error(f"AI processing failed: {e}")

# ─────────────────────────────────────────────
# Router
# ─────────────────────────────────────────────
if st.session_state.logged_in:
    show_main_app()
else:
    show_login()
