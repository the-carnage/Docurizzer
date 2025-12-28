import streamlit as st
from transformers import pipeline
from PIL import Image
import pytesseract
import pdfplumber
import tempfile
import os

# Page config
st.set_page_config(page_title="Docurizzer - Document Summarizer", layout="centered")
st.title("📄🖼 Docurizzer")
st.markdown("*Extract and summarize text from documents, images, or paste your own text*")

# Load summarization model
@st.cache_resource
def load_model():
    return pipeline("summarization", model="t5-small")

summarizer = load_model()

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

# Input method selection
input_method = st.radio(
    "Choose input method:",
    ["📝 Paste Text", "📄 Upload PDF", "🖼 Upload Image"],
    horizontal=True
)

text = ""

if input_method == "📝 Paste Text":
    st.subheader("📝 Enter Your Text")
    text = st.text_area(
        "Paste or type your text here:",
        height=250,
        placeholder="Enter the text you want to summarize..."
    )

elif input_method == "📄 Upload PDF":
    uploaded_file = st.file_uploader(
        "Upload a PDF file",
        type=["pdf"]
    )
    
    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            file_path = tmp.name
        
        text = extract_text_from_pdf(file_path)
        
        st.subheader("📃 Extracted Text (Preview)")
        st.text_area("", text[:3000], height=200, disabled=True)

elif input_method == "🖼 Upload Image":
    uploaded_file = st.file_uploader(
        "Upload an image (PNG, JPG, JPEG)",
        type=["png", "jpg", "jpeg"]
    )
    
    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(uploaded_file.read())
            file_path = tmp.name
        
        image = Image.open(file_path)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        with st.spinner("Extracting text from image..."):
            text = extract_text_from_image(image)
        
        st.subheader("📃 Extracted Text (Preview)")
        st.text_area("", text[:3000], height=200, disabled=True)

# Summarize button
if text.strip():
    if st.button("🚀 Summarize", type="primary"):
        with st.spinner("Summarizing..."):
            # Handle text length for T5 model
            input_text = text[:4000] if len(text) > 4000 else text
            
            summary = summarizer(
                input_text,
                max_length=150,
                min_length=40,
                do_sample=False
            )[0]["summary_text"]

        st.subheader("📝 Summary")
        st.success(summary)
        
        # Copy button
        st.download_button(
            label="📋 Download Summary",
            data=summary,
            file_name="summary.txt",
            mime="text/plain"
        )
else:
    st.info("👆 Please provide some text using one of the methods above.")
