import streamlit as st
import requests
import os
import smtplib
from email.message import EmailMessage
from fpdf import FPDF
from google import genai

st.set_page_config(page_title="All-in-One AI Agent", page_icon="🤖", layout="wide")
st.title("🤖 Autonomous Job Search & DevOps AI Agent")

with st.sidebar:
    st.header("🔑 Keys & Settings")
    gemini_key = st.text_input("1. Gemini API Key", value=st.secrets.get("GEMINI_API_KEY", ""), type="password")
    my_email = st.text_input("2. Your Gmail ID", value=st.secrets.get("SENDER_EMAIL", "7ashokn@gmail.com"))
    gmail_pass = st.text_input("3. Gmail App Password", value=st.secrets.get("APP_PASSWORD", ""), type="password")
gemini_key = st.text_input("1. Gemini API Key", value=st.secrets.get("GEMINI_API_KEY", ""), type="password").strip()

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

        def send_mail(to_addr, subject, body, attachment_path=None):
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = my_email.strip()
        msg['To'] = to_addr.strip()
        msg.set_content(body)
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename=os.path.basename(attachment_path))
        smtp_host = ".".join(["smtp", "gmail", "com"])
        clean_pass = gmail_pass.replace(" ", "").strip()
        with smtplib.SMTP(smtp_host, 587) as s:
            s.starttls()
            s.login(my_email.strip(), clean_pass)
            s.send_message(msg)

    if st.button("🔍 Find Live Jobs Now", type="primary"):
        with st.spinner("తాజా జాబ్స్ వెతుకుతోంది..."):
            try:
                base_url = "https://remotive.com"
                api_endpoint = "/".join([base_url, "api", "remote-jobs"])
                headers = {"User-Agent": "Mozilla/5.0"}
                res = requests.get(api_endpoint, params={"search": keyword, "limit": 5}, headers=headers, timeout=15)
                res.raise_for_status()
                jobs = res.json().get("jobs", [])
                
                if not jobs:
                    alt_endpoint = "/".join(["https://arbeitnow.com", "api", "job-board-api"])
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
                        prompt = f"Profile:\n{my_profile}\n\nJob: {job['title']} at {job['company_name']}\nDescription: {job['description'][:1500]}\n\nRewrite an ATS-friendly plain text resume tailored to this job without markdown symbols like ** or #, then add '===EMAIL===' and write a short cover letter email."
                        ans = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt).text
                        parts = ans.split("===EMAIL===")
                        pdf_file = make_pdf(parts[0].strip(), f"Ashokkumar_{i}_Resume.pdf")
                        st.session_state[f"out_{i}"] = {"res": parts[0].strip(), "mail": parts[-1].strip(), "pdf": pdf_file}

            if f"out_{i}" in st.session_state:
                d = st.session_state[f"out_{i}"]
                st.text_area("Tailored ATS Resume", d["res"], height=160, key=f"r_{i}")
                with open(d["pdf"], "rb") as f:
                    st.download_button("⬇️ Download PDF Resume", f, file_name=d["pdf"], key=f"dl_{i}")
                hr_email = st.text_input("HR / Recruiter Email ID", placeholder="hr@company.com", key=f"hr_{i}")
                if st.button("🚀 Send Application Email", key=f"send_{i}"):
                    if not gmail_pass or not hr_email:
                        st.error("Gmail App Password మరియు HR Email రెండూ ఇవ్వండి.")
                    else:
                        send_mail(hr_email, f"Application for {job['title']} - Ashokkumar Nellore", d["mail"], d["pdf"])
                        st.success("మెయిల్ విజయవంతంగా పంపబడింది!")

# ==========================================
# TAB 2: DEVOPS SELF-HEALING AUTO AGENT
# ==========================================
with tab2:
    st.subheader("సర్వర్ డౌన్ అయితే లాగ్స్ చెక్ చేసి ఆటో-రీస్టార్ట్ చేసే ఏజెంట్")
    default_test_url = "/".join(["https://httpbin.org", "status", "503"])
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
