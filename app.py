import streamlit as st
import pdfplumber
import pytesseract
from PIL import Image
import pandas as pd
import io

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
VALID_USER = {"username": "admin", "password": "admin123"}

st.set_page_config(
    page_title="Document Extractor",
    page_icon="📄",
    layout="centered",
)

# ─────────────────────────────────────────────
# Session state initialisation
# ─────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ─────────────────────────────────────────────
# Helper: text extraction
# ─────────────────────────────────────────────
def extract_from_pdf(file) -> str:
    text_parts = []
    with pdfplumber.open(file) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {i} ---\n{page_text}")
    return "\n\n".join(text_parts) if text_parts else "No text could be extracted from this PDF."

def extract_from_image(file) -> str:
    image = Image.open(file)
    text = pytesseract.image_to_string(image)
    return text.strip() if text.strip() else "No text could be extracted from this image."

def extract_from_excel(file) -> str:
    xl = pd.ExcelFile(file)
    parts = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        parts.append(f"--- Sheet: {sheet} ---\n{df.to_string(index=False)}")
    return "\n\n".join(parts) if parts else "No data found in this Excel file."

# ─────────────────────────────────────────────
# Login page
# ─────────────────────────────────────────────
def show_login():
    st.markdown("<h1 style='text-align:center'>🔐 Document Extractor</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:gray;'>Sign in to continue</p>", unsafe_allow_html=True)
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        login_btn = st.button("Login", use_container_width=True, type="primary")

        if login_btn:
            if username == VALID_USER["username"] and password == VALID_USER["password"]:
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Invalid username or password.")

# ─────────────────────────────────────────────
# Main app page
# ─────────────────────────────────────────────
def show_main_app():
    # Header row with logout
    col_title, col_btn = st.columns([5, 1])
    with col_title:
        st.markdown("<h1>📄 Document Text Extractor</h1>", unsafe_allow_html=True)
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

    st.markdown("Upload a **PDF**, **Image**, or **Excel** file to extract its text content.")
    st.markdown("---")

    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "jpg", "jpeg", "png", "xlsx"],
        help="Supported formats: PDF, JPG, PNG, XLSX",
    )

    if uploaded_file is not None:
        file_type = uploaded_file.name.split(".")[-1].lower()

        st.markdown(f"**File:** `{uploaded_file.name}`  |  **Type:** `{file_type.upper()}`")
        st.markdown("")

        extract_btn = st.button("🔍 Extract Text", type="primary", use_container_width=True)

        if extract_btn:
            with st.spinner("Extracting text…"):
                try:
                    if file_type == "pdf":
                        result = extract_from_pdf(uploaded_file)

                    elif file_type in ("jpg", "jpeg", "png"):
                        result = extract_from_image(uploaded_file)

                    elif file_type == "xlsx":
                        result = extract_from_excel(uploaded_file)

                    else:
                        result = "Unsupported file type."

                    st.markdown("### 📋 Extracted Text")
                    st.text_area(
                        label="",
                        value=result,
                        height=400,
                        label_visibility="collapsed",
                    )
                    st.download_button(
                        label="⬇️ Download as .txt",
                        data=result.encode("utf-8"),
                        file_name=f"{uploaded_file.name}_extracted.txt",
                        mime="text/plain",
                    )

                except Exception as e:
                    st.error(f"An error occurred during extraction: {e}")
    else:
        st.info("⬆️ Upload a file above to get started.")

# ─────────────────────────────────────────────
# Router
# ─────────────────────────────────────────────
if st.session_state.logged_in:
    show_main_app()
else:
    show_login()
