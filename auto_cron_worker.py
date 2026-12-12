import os
import requests
import smtplib
from email.message import EmailMessage
from google import genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")

def run_daily_agent():
    api_endpoint = "/".join(["https://remotive.com", "api", "remote-jobs"])
    res = requests.get(api_endpoint, params={"search": "DevOps", "limit": 5}, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    jobs = res.json().get("jobs", [])
    if not jobs:
        return

    client = genai.Client(api_key=GEMINI_API_KEY)
    job_list_text = "\n".join([f"- {j['title']} at {j['company_name']} ({j['url']})" for j in jobs])
    
    prompt = f"Summarize these top DevOps jobs for Ashokkumar Nellore and suggest top 5 ATS keywords to highlight today:\n{job_list_text}"
    ai_summary = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt).text

    body = f"🤖 Daily Autonomous Job Agent Report:\n\n{ai_summary}\n\nDirect Links:\n{job_list_text}"

    msg = EmailMessage()
    msg['Subject'] = f"🤖 Daily AI Job Agent: {len(jobs)} New DevOps Jobs"
    msg['From'] = SENDER_EMAIL
    msg['To'] = SENDER_EMAIL
    msg.set_content(body)

    smtp_host = ".".join(["smtp", "gmail", "com"])
    with smtplib.SMTP_SSL(smtp_host, 465) as smtp:
        smtp.login(SENDER_EMAIL, APP_PASSWORD)
        smtp.send_message(msg)

if __name__ == "__main__":
    run_daily_agent()
