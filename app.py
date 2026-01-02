import streamlit as st
from transformers import pipeline

st.set_page_config(page_title="Docurizzer - Document Summarizer", layout="centered")
st.title("Docurizzer")
st.markdown("*Paste your own text to summarize*")


@st.cache_resource
def load_model():
    return pipeline("summarization", model="t5-small")

summarizer = load_model()

st.subheader("Enter Your Text")
text = st.text_area(
    "Paste or type your text here:",
    height=250,
    placeholder="Enter the text you want to summarize..."
)

# Summarize button
if text.strip():
    if st.button("Summarize", type="primary"):
        with st.spinner("Summarizing..."):
            # Handle text length for T5 model
            input_text = text[:4000] if len(text) > 4000 else text
            
            summary = summarizer(
                input_text,
                max_length=150,
                min_length=40,
                do_sample=False
            )[0]["summary_text"]

        st.subheader("Summary")
        st.success(summary)
        
        # Copy button
        st.download_button(
            label="Download Summary",
            data=summary,
            file_name="summary.txt",
            mime="text/plain"
        )
else:
    st.info("Please provide some text using one of the methods above.")
