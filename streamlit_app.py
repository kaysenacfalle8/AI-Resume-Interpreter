import streamlit as st
import PyPDF2
import docx
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI()

# --- PAGE CONFIG ---
st.set_page_config(page_title="AI Résumé Analyzer", page_icon="", layout="centered")

# --- APP TITLE ---
st.title(" AI-Powered Résumé Analyzer")
st.write("Upload your résumé and paste a job description to get a keyword match, missing skills, and improvement tips.")

# --- FILE HANDLING FUNCTIONS ---
def extract_text_from_pdf(uploaded_file):
    """Extracts text from a PDF file."""
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text.strip()

def extract_text_from_docx(uploaded_file):
    """Extracts text from a DOCX file."""
    doc = docx.Document(uploaded_file)
    return "\n".join([p.text for p in doc.paragraphs if p.text]).strip()

# --- USER INPUTS ---
uploaded_resume = st.file_uploader("📄 Upload your résumé (PDF or DOCX)", type=["pdf", "docx"])
job_description = st.text_area("💼 Paste the Job Description", height=200)

# --- ANALYZE BUTTON ---
if st.button("Analyze"):
    if uploaded_resume and job_description:
        try:
            # Extract résumé text
            if uploaded_resume.name.endswith(".pdf"):
                resume_text = extract_text_from_pdf(uploaded_resume)
            else:
                resume_text = extract_text_from_docx(uploaded_resume)

            if not resume_text:
                st.error("Couldn't read text from résumé. Try a different file format.")
            else:
                st.info("Running analysis... please wait ⏳")

                # Build prompt for GPT
                prompt = f"""
                You are an expert career advisor.
                Compare the following résumé to this job description and provide:
                1. A keyword and skill match percentage.
                2. Missing keywords or experience gaps.
                3. 3 specific, actionable résumé improvement suggestions.

                JOB DESCRIPTION:
                {job_description}

                RÉSUMÉ:
                {resume_text}
                """

                # Send to OpenAI
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=600
                )

                # Display results
                st.subheader("📊 Analysis Results:")
                st.write(response.choices[0].message.content)
        except Exception as e:
            st.error(f"Error: {e}")
    else:
        st.warning("Please upload your résumé and paste a job description before analyzing.")

# --- FOOTER ---
st.markdown("---")
st.caption("Built by Kaysen Acfalle • Powered by OpenAI API + Streamlit 🔥")
