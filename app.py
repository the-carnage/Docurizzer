import streamlit as st
from transformers import pipeline
from PIL import Image
import pytesseract
import pdfplumber
import tempfile
import os

# Page config
st.set_page_config(page_title="PDF & Image Summarizer", layout="centered")
st.title("📄🖼 Document Summarizer")

# Load summarization model
@st.cache_resource
def load_model():
    return pipeline("summarization", model="t5-small")

summarizer = load_model()

# File uploader
uploaded_file = st.file_uploader(
    "Upload PDF or Image",
    type=["pdf", "png", "jpg", "jpeg"]
)

def extract_text_from_image(image):
    return pytesseract.image_to_string(image)

def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text

if uploaded_file:
    # Save temp file
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        file_path = tmp.name

    ext = os.path.splitext(uploaded_file.name)[1].lower()

    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    else:
        image = Image.open(file_path)
        text = extract_text_from_image(image)

    st.subheader("📃 Extracted Text (Preview)")
    st.text_area("", text[:3000], height=200)

    if st.button("Summarize"):
        with st.spinner("Summarizing..."):
            summary = summarizer(
                text,
                max_length=120,
                min_length=40,
                do_sample=False
            )[0]["summary_text"]

        st.subheader("📝 Summary")
        st.success(summary)
