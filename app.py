from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import fitz
from groq import Groq
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO


# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="ATS Resume Scanner", layout="wide")


# ---------------- SESSION STATE ----------------
if "cover_letter" not in st.session_state:
    st.session_state.cover_letter = ""

if "cold_email" not in st.session_state:
    st.session_state.cold_email = ""

if "history" not in st.session_state:
    st.session_state.history = []


# ---------------- GROQ RESPONSE FUNCTION ----------------
def get_groq_response(final_prompt):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": final_prompt}
        ],
        temperature=0.3,
        max_tokens=1200
    )

    return completion.choices[0].message.content


# ---------------- PDF TEXT EXTRACTION ----------------
def extract_resume_text(uploaded_file):
    uploaded_file.seek(0)
    pdf_bytes = uploaded_file.read()

    pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

    text = ""
    for page in pdf_document:
        text += page.get_text()

    return text


# ---------------- PDF CREATOR ----------------
def create_pdf(text):
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    for line in text.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 8))

    doc.build(story)
    buffer.seek(0)

    return buffer


# ---------------- PROMPTS ----------------
input_prompt1 = """
You are an advanced ATS Applicant Tracking System with expertise in resume analysis,
career guidance, and technical recruitment.

Analyze the uploaded resume carefully and provide:

1. Professional Summary
2. Key Skills
3. Technical Skills
4. Projects & Experience Overview
5. Strengths of the Resume
6. Weak Areas / Missing Skills
7. ATS Score out of 100
8. Suggestions for Improvement
9. Best Suitable Job Roles based on the resume

Provide the response in a professional and structured format.
"""

input_prompt2 = """
You are an expert career coach, ATS specialist, and technical recruiter.

Analyze the uploaded resume and suggest how the candidate can improve their skills.

Include:
1. Missing technical skills
2. Missing soft skills
3. Industry-relevant tools or technologies to learn
4. Certifications that can improve the profile
5. Project suggestions to strengthen the resume
6. Suggestions to improve ATS score
7. Suggestions to improve resume impact for recruiters
8. Recommended learning roadmap
"""

input_prompt3 = """
You are an advanced ATS resume analyzer.

Compare the resume with the job description and identify missing keywords.

Categorize them into:
1. Technical skills
2. Soft skills
3. Tools
4. Frameworks
5. Platforms
6. Action verbs
7. ATS keywords

Also suggest where these keywords can be added naturally in the resume.
"""

input_prompt4 = """
You are an expert ATS system and technical recruiter.

Compare the resume with the job description and provide:

1. Overall match percentage
2. Matching skills
3. Missing skills
4. Matching experience
5. Missing requirements
6. ATS compatibility analysis
7. Strengths for this role
8. Weak areas for this role
9. Final hiring recommendation
10. Suggestions to tailor the resume better for this job
"""

input_prompt5 = """
Generate a highly professional and personalized cover letter based on the resume
and job description.

The cover letter should be:
1. Tailored specifically for the job role
2. Professional and confident
3. ATS-friendly
4. Ready to send directly to recruiters
5. Written in proper business format
"""

input_prompt6 = """
Generate a professional AI-assisted cold email/message to send to recruiters or hiring managers.

The email should:
1. Introduce the candidate professionally
2. Highlight relevant skills and experience
3. Express genuine interest in the role/company
4. Include a polite call to action
5. Be suitable for LinkedIn or email outreach
"""


# ---------------- ANALYSIS FUNCTION ----------------
def run_ats_analysis(prompt, task_name):
    if uploaded_file is None:
        st.warning("Please upload a resume PDF.")
        return ""

    resume_text = extract_resume_text(uploaded_file)

    final_prompt = f"""
Job Description:
{input_text}

Resume:
{resume_text}

Task:
{prompt}
"""

    with st.spinner("Generating response..."):
        response = get_groq_response(final_prompt)

    st.session_state.history.append(
        {
            "task": task_name,
            "response": response
        }
    )

    return response


# ---------------- PARAPHRASE FUNCTION ----------------
def paraphrase_text(original_text, content_type):
    final_prompt = f"""
Paraphrase and improve the following {content_type}.
Make it more professional, polished, natural, and recruiter-friendly.
Do not change the meaning.

Original:
{original_text}
"""

    with st.spinner("Generating paraphrased version..."):
        response = get_groq_response(final_prompt)

    st.session_state.history.append(
        {
            "task": f"Paraphrased {content_type}",
            "response": response
        }
    )

    return response


# ---------------- MAIN UI ----------------
st.title("ATS Tracking Software")

left_col, right_col = st.columns([1, 2])


# ---------------- LEFT SIDE INPUTS ----------------
with left_col:
    st.subheader("Inputs")

    input_text = st.text_area(
        "Job Description:",
        key="input",
        height=250
    )

    uploaded_file = st.file_uploader(
        "Upload your Resume in PDF format.",
        type=["pdf"]
    )

    if uploaded_file is not None:
        st.success("PDF Uploaded Successfully")

    submit1 = st.button("Tell me about your Resume", use_container_width=True)
    submit2 = st.button("How can I improve skills in my resume", use_container_width=True)
    submit3 = st.button("Show missing keywords", use_container_width=True)
    submit4 = st.button("Resume match with job description", use_container_width=True)
    submit5 = st.button("Provide cover letter", use_container_width=True)
    submit6 = st.button("Provide cold email", use_container_width=True)

    if st.button("Clear History", use_container_width=True):
        st.session_state.history = []
        st.session_state.cover_letter = ""
        st.session_state.cold_email = ""
        st.success("History cleared.")


# ---------------- RIGHT SIDE OUTPUTS ----------------
with right_col:
    st.subheader("Output")

    if submit1:
        response = run_ats_analysis(input_prompt1, "Resume Analysis")
        st.write(response)

    elif submit2:
        response = run_ats_analysis(input_prompt2, "Skill Improvement")
        st.write(response)

    elif submit3:
        response = run_ats_analysis(input_prompt3, "Missing Keywords")
        st.write(response)

    elif submit4:
        response = run_ats_analysis(input_prompt4, "Resume Job Match")
        st.write(response)

    elif submit5:
        st.session_state.cover_letter = run_ats_analysis(
            input_prompt5,
            "Cover Letter"
        )

    elif submit6:
        st.session_state.cold_email = run_ats_analysis(
            input_prompt6,
            "Cold Email"
        )

    if st.session_state.cover_letter:
        st.markdown("---")
        st.subheader("Cover Letter")

        st.write(st.session_state.cover_letter)

        pdf_file = create_pdf(st.session_state.cover_letter)

        st.download_button(
            label="Download Cover Letter as PDF",
            data=pdf_file,
            file_name="cover_letter.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        if st.button("Paraphrase Cover Letter", use_container_width=True):
            st.session_state.cover_letter = paraphrase_text(
                st.session_state.cover_letter,
                "cover letter"
            )
            st.rerun()

    if st.session_state.cold_email:
        st.markdown("---")
        st.subheader("Cold Email")

        st.write(st.session_state.cold_email)

        if st.button("Paraphrase Cold Email", use_container_width=True):
            st.session_state.cold_email = paraphrase_text(
                st.session_state.cold_email,
                "cold email"
            )
            st.rerun()

    if st.session_state.history:
        st.markdown("---")
        st.subheader("Conversation History")

        for i, item in enumerate(reversed(st.session_state.history), start=1):
            with st.expander(f"{i}. {item['task']}"):
                st.write(item["response"])