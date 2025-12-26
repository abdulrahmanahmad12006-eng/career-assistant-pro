import streamlit as st
import pandas as pd
import base64
from datetime import datetime
from src.parse_cv import parse_cv
from src.parse_job import parse_job_description
from src.match_engine import calculate_match, recommend_careers
from src.roadmap import generate_roadmap
from src.utils import load_nlp, save_history, load_history
from fpdf import FPDF

# Page Config
st.set_page_config(
    page_title="Career Assistant Pro",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PREMIUM CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

    :root {
        --primary: #00f2fe;
        --secondary: #4facfe;
        --accent: #f093fb;
        --bg-dark: #0f172a;
        --card-bg: rgba(30, 41, 59, 0.7);
        --glass-border: rgba(255, 255, 255, 0.1);
    }

    * { font-family: 'Inter', sans-serif; }

    .stApp {
        background: radial-gradient(circle at top right, #1e293b, #0f172a);
    }

    .glass-card {
        background: var(--card-bg);
        backdrop-filter: blur(12px);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    .main-header {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 10px;
    }

    .score-circle {
        width: 150px;
        height: 150px;
        border-radius: 50%;
        background: conic-gradient(var(--primary) calc(var(--score) * 1%), #1e293b 0);
        display: flex;
        justify-content: center;
        align-items: center;
        position: relative;
        margin: 0 auto;
    }

    .score-circle::after {
        content: '';
        position: absolute;
        width: 125px;
        height: 125px;
        border-radius: 50%;
        background: #0f172a;
    }

    .score-inner { position: relative; z-index: 10; text-align: center; }
    .score-value { font-size: 2.5rem; font-weight: 800; color: white; }

    .skill-tag {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        margin: 4px;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .tag-match { background: rgba(16, 185, 129, 0.1); color: #10b981; }
    .tag-missing { background: rgba(239, 68, 68, 0.1); color: #ef4444; }

    .roadmap-item {
        border-left: 2px solid var(--secondary);
        padding-left: 15px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

def create_pdf_report(score, present, missing, roadmap):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Career Match Analysis Report", 0, 1, "C")
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Match Score: {score}%", 0, 1)
    pdf.ln(5)
    
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Skills Found:", 0, 1)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 5, ", ".join(present))
    
    pdf.ln(5)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Skills Needed:", 0, 1)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 5, ", ".join(missing))
    
    return pdf.output(dest="S").encode("latin-1")

# Sidebar
with st.sidebar:
    st.markdown("<h1 style='text-align: center;'>🚀</h1>", unsafe_allow_html=True)
    st.title("Career Pro")
    st.markdown("---")
    
    # Navigation
    menu = st.radio("Navigate", ["Analysis", "History"])
    
    st.markdown("---")
    st.caption("v2.1 | Privacy First")

if menu == "Analysis":
    st.markdown('<div class="main-header">Career Fit AI</div>', unsafe_allow_html=True)
    
    col_u1, col_u2 = st.columns([1, 1])
    with col_u1:
        uploaded_file = st.file_uploader("📂 Upload CV (PDF)", type=["pdf"])
    with col_u2:
        job_description = st.text_area("📝 Job Details", height=100)

    analyze_btn = st.button("🔥 Run Analysis", type="primary", use_container_width=True)

    if analyze_btn:
        if not uploaded_file or not job_description:
            st.warning("Please provide both inputs.")
        else:
            with st.spinner("Analyzing..."):
                nlp = load_nlp()
                cv_text, cv_skills = parse_cv(uploaded_file.read())
                jd_skills = parse_job_description(job_description)
                score, missing, present = calculate_match(jd_skills, cv_skills)
                roadmap = generate_roadmap(missing)
                
                # Save to history
                save_history({
                    "score": score,
                    "present": list(present.keys()),
                    "missing": list(missing.keys())
                })
                
                # UI Results
                st.markdown(f"""
                <div class="glass-card">
                    <div class="score-circle" style="--score: {score}">
                        <div class="score-inner">
                            <div class="score-value">{int(score)}%</div>
                            <div class="score-label">Match</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown('<div class="glass-card"><h3>✅ Found</h3>', unsafe_allow_html=True)
                    st.markdown("".join([f'<span class="skill-tag tag-match">{s}</span>' for s in present]), unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                with c2:
                    st.markdown('<div class="glass-card"><h3>🎯 Missing</h3>', unsafe_allow_html=True)
                    st.markdown("".join([f'<span class="skill-tag tag-missing">{s}</span>' for s in missing]), unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                if roadmap:
                    st.markdown("### 🗺️ Your Roadmap")
                    for item in roadmap:
                        with st.expander(f"📌 {item['skill']}"):
                            st.write(item['why'])
                            st.info(f"Project: {item['project']}")

                pdf_bytes = create_pdf_report(score, list(present.keys()), list(missing.keys()), roadmap)
                st.download_button("📥 Download Report", pdf_bytes, "report.pdf", "application/pdf")

else:
    st.markdown('<div class="main-header">History</div>', unsafe_allow_html=True)
    history = load_history()
    if not history:
        st.info("No past analyses found.")
    else:
        for entry in reversed(history):
            with st.container():
                st.markdown(f"""
                <div class="glass-card">
                    <div style="display: flex; justify-content: space-between;">
                        <span>📅 {entry['timestamp']}</span>
                        <span style="color: var(--primary); font-weight: bold;">Score: {entry['score']}%</span>
                    </div>
                    <p style="font-size: 0.8rem; color: #94a3b8; margin-top: 10px;">
                        Skills: {", ".join(entry['present'][:5])}...
                    </p>
                </div>
                """, unsafe_allow_html=True)
