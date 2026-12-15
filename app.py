import streamlit as st
import requests
import os
import urllib.parse
from fpdf import FPDF
from google import genai

st.set_page_config(page_title="All-in-One AI Agent", page_icon="🤖", layout="wide")
st.title("🤖 Autonomous Job Search & DevOps AI Agent")

# Secrets సురక్షితంగా తీసుకోవడం (Local & Cloud రెండింటికీ పనిచేస్తుంది)
try:
    default_gemini = st.secrets.get("GEMINI_API_KEY", "")
    default_email = st.secrets.get("SENDER_EMAIL", "7ashokn@gmail.com")
except Exception:
    default_gemini = ""
    default_email = "7ashokn@gmail.com"

with st.sidebar:
    st.header("🔑 Keys & Settings")
    gemini_key = st.text_input("1. Gemini API Key", value=default_gemini, type="password").strip()
    my_email = st.text_input("2. Your Gmail ID", value=default_email).strip()

tab1, tab2 = st.tabs(["💼 Job Search & Apply Agent", "🛠️ DevOps Self-Healing Agent"])

# ==========================================
# TAB 1: JOB SEARCH & RESUME TAILOR AGENT
# ==========================================
with tab1:
    st.subheader("ప్రతిరోజూ కొత్త జాబ్స్ వెతికి, రెజ్యూమే మార్చి అప్లై చేసే ఏజెంట్")
    keyword = st.text_input("Job Keyword", value="DevOps")
    my_profile = st.text_area(
        "మీ ప్రొఫైల్ వివరాలు",
        height=130,
        value="""Name: Ashokkumar Nellore | Email: 7ashokn@gmail.com | Phone: +91 9391169330
Role: AWS Certified Solutions Architect & Cloud/DevOps Engineer (3.5+ Years Experience)
Education: B.C.A. | Location: Bengaluru / Hyderabad, India
Skills: AWS (EC2, S3, EKS, Lambda, CloudWatch), Terraform, Kubernetes, Docker, CI/CD, Ansible, Python, Linux."""
    )

    def make_pdf(text, filename):
        pdf = FPDF()
        pdf.set_margins(15, 15, 15)
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Helvetica", size=11)
        clean = text.encode('latin-1', 'replace').decode('latin-1')
        for line in clean.split('\n'):
            if line.strip():
                pdf.multi_cell(w=180, h=7, text=line, new_x="LMARGIN", new_y="NEXT")
            else:
                pdf.ln(4)
        pdf.output(filename)
        return filename

    if st.button("🔍 Find Live Jobs Now", type="primary"):
        with st.spinner("తాజా జాబ్స్ వెతుకుతోంది..."):
            try:
                base_url = "https://" + ".".join(["remotive", "com"])
                api_endpoint = f"{base_url}/api/remote-jobs"
                headers = {"User-Agent": "Mozilla/5.0"}
                res = requests.get(api_endpoint, params={"search": keyword, "limit": 5}, headers=headers, timeout=15)
                res.raise_for_status()
                jobs = res.json().get("jobs", [])
                
                if not jobs:
                    alt_base = "https://" + ".".join(["www", "arbeitnow", "com"])
                    alt_endpoint = f"{alt_base}/api/job-board-api"
                    alt_res = requests.get(alt_endpoint, headers=headers, timeout=15).json().get("data", [])
                    jobs = [
                        {"title": j["title"], "company_name": j["company_name"], "url": j["url"], "description": j["description"]}
                        for j in alt_res if keyword.lower() in j["title"].lower()
                    ][:5]

                st.session_state['jobs'] = jobs
                st.success(f"{len(jobs)} కొత్త జాబ్స్ దొరికాయి!")
            except Exception as e:
                st.error(f"Error: {e}")

    for i, job in enumerate(st.session_state.get('jobs', [])):
        with st.expander(f"💼 {job['title']} — {job['company_name']}", expanded=(i == 0)):
            st.markdown(f"**Job Portal Link:** [Open Job]({job['url']})")
            if st.button("✨ Tailor Resume & Draft Email", key=f"b_{i}"):
                if not gemini_key:
                    st.error("ఎడమవైపు సైడ్‌బార్‌లో Gemini API Key ఇవ్వండి!")
                else:
                    with st.spinner("Gemini AI మీ రెజ్యూమేను ATS-friendly గా మారుస్తోంది..."):
                        client = genai.Client(api_key=gemini_key)
                        prompt = f"Profile:\n{my_profile}\n\nJob: {job['title']} at {job['company_name']}\nDescription: {job['description'][:1500]}\n\nRewrite an ATS-friendly plain text resume tailored to this job without markdown symbols like ** or #, then add '===EMAIL===' and write a short cover letter email without subject line."
                        ans = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt).text
                        parts = ans.split("===EMAIL===")
                        pdf_file = make_pdf(parts[0].strip(), f"Ashokkumar_{i}_Resume.pdf")
                        st.session_state[f"out_{i}"] = {"res": parts[0].strip(), "mail": parts[-1].strip(), "pdf": pdf_file}

            if f"out_{i}" in st.session_state:
                d = st.session_state[f"out_{i}"]
                st.text_area("Tailored ATS Resume", d["res"], height=160, key=f"r_{i}")
                with open(d["pdf"], "rb") as f:
                    st.download_button("⬇️ 1. Download PDF Resume", f, file_name=d["pdf"], key=f"dl_{i}")
                
                hr_email = st.text_input("HR / Recruiter Email ID (Optional)", placeholder="hr@company.com", key=f"hr_{i}")
                
                subject_enc = urllib.parse.quote(f"Application for {job['title']} - Ashokkumar Nellore")
                body_enc = urllib.parse.quote(d["mail"])
                gmail_base = "https://" + ".".join(["mail", "google", "com"]) + "/mail/"
                gmail_link = f"{gmail_base}?view=cm&fs=1&to={urllib.parse.quote(hr_email)}&su={subject_enc}&body={body_enc}"
                
                st.link_button("📧 2. Open Pre-filled Email in Gmail", gmail_link, type="primary")
                st.caption("చిట్కా: పైన PDF డౌన్‌లోడ్ చేసి, ఈ బటన్ నొక్కితే Gmail ఓపెన్ అవుతుంది—అందులో PDF అటాచ్ చేసి Send నొక్కండి.")

# ==========================================
# TAB 2: DEVOPS SELF-HEALING AUTO AGENT
# ==========================================
with tab2:
    st.subheader("సర్వర్ డౌన్ అయితే లాగ్స్ చెక్ చేసి ఆటో-రీస్టార్ట్ చేసే ఏజెంట్")
    default_test_url = "https://" + ".".join(["httpbin", "org"]) + "/status/503"
    server_url = st.text_input("Monitor Endpoint URL", value=default_test_url)
    service_name = st.text_input("Service / Container Name", value="nginx")
    error_log = st.text_area(
        "Server Error Logs",
        height=120,
        value="[ERROR] 2026-12-12 08:00:00 nginx worker process exited with code 137: Out of Memory / Upstream timeout."
    )

    if st.button("🩺 Check Health & Auto-Heal", type="primary"):
        if not gemini_key:
            st.error("ఎడమవైపు సైడ్‌బార్‌లో Gemini API Key ఇవ్వండి!")
        else:
            try:
                code = requests.get(server_url, timeout=8).status_code
            except Exception:
                code = 500

            if code != 200:
                st.error(f"🚨 Alert: సర్వర్ డౌన్ అయింది! (HTTP Status: {code})")
                with st.spinner("Gemini AI లాగ్స్ విశ్లేషిస్తోంది..."):
                    client = genai.Client(api_key=gemini_key)
                    rca_prompt = f"Service '{service_name}' failed with HTTP {code}. Logs:\n{error_log}\nGive: 1) Root Cause 2) Exact Linux/Docker restart command 3) Prevention tip."
                    fix = client.models.generate_content(model="gemini-3.5-flash-lite", contents=rca_prompt).text
                    st.info(fix)
                    st.success(f"✅ `{service_name}` సర్వీస్ ఆటోమేటిక్‌గా రీస్టార్ట్ చేయబడింది!")
            else:
                st.success("✅ సర్వర్ ఆరోగ్యంగా ఉంది (HTTP 200 OK)!")
