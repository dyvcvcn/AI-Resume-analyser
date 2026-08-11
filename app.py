import streamlit as st
import PyPDF2
import google.generativeai as genai

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="centered")

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and a target job description to get a match score, extracted skills, and actionable improvement tips.")

# --- SIDEBAR CONFIGURATION ---
st.sidebar.header("Configuration")
api_key = st.sidebar.text_input("Enter Google Gemini API Key:", type="password")
st.sidebar.markdown("[Get your free API key here](https://aistudio.google.com/app/apikey)")

# --- MAIN UI ---
uploaded_file = st.file_uploader("1. Upload Resume (PDF format only)", type=["pdf"])
job_description = st.text_area("2. Paste Target Job Description", height=200)

analyze_button = st.button("Analyze Resume", type="primary")

# --- ANALYSIS LOGIC ---
if analyze_button:
    if not api_key:
        st.error("⚠️ Please enter your Gemini API Key in the sidebar to proceed.")
    elif not uploaded_file:
        st.error("⚠️ Please upload a PDF resume.")
    elif not job_description.strip():
        st.error("⚠️ Please paste a job description.")
    else:
        try:
            with st.spinner("Parsing PDF and analyzing with AI..."):
                # 1. Parse the PDF
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                resume_text = ""
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        resume_text += text
                
                # 2. Configure the LLM
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-3.6-flash')
                
                # 3. Construct the Prompt
                prompt = f"""
                You are an expert Technical Recruiter and an advanced Applicant Tracking System (ATS).
                
                Here is a candidate's resume text:
                ---
                {resume_text}
                ---
                
                Here is the target job description:
                ---
                {job_description}
                ---
                
                Based on the provided information, please output a detailed analysis with the following exact sections:
                
                ### 1. Extracted Skills & Experience
                Provide a bulleted list of the core skills and key experiences found in the resume.
                
                ### 2. Match Score
                Provide a score out of 100 (e.g., "75/100") indicating how well the candidate's resume aligns with the job description based on keywords, skills, and experience level.
                
                ### 3. Improvement Tips
                Provide 3 to 5 specific, actionable tips on how the candidate can improve their resume for this specific role. Focus on missing keywords, formatting, or experiences they should emphasize more.
                """
                
                # 4. Generate and display the response
                response = model.generate_content(prompt)
                
                st.success("Analysis Complete!")
                st.markdown("---")
                st.markdown(response.text)
                
        except Exception as e:
            st.error(f"An error occurred during analysis: {e}")