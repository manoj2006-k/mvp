import streamlit as st
import json
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from groq import Groq

# -----------------------------
# API KEY
# -----------------------------
API_KEY = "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"
client = Groq(api_key=API_KEY)

# -----------------------------
# EMAIL CONFIG
# -----------------------------
SENDER_EMAIL = "mano.kallagunta.2006@gmail.com"
APP_PASSWORD = "jthj fnsn rrbd nlun"
# -----------------------------
# DATABASE LOADERS
# -----------------------------
def load_hospital_db():
    try:
        with open("hospitals.json", "r") as f:
            return json.load(f)
    except:
        return []

def load_family_contacts():
    try:
        with open("family_contacts.json", "r") as f:
            return json.load(f)
    except:
        return {}

# -----------------------------
# EMAIL SENDER
# -----------------------------
def send_email_to_children(family_db, message):

    emails = []

    for person in family_db.values():
        emails.extend(person.get("children_emails", []))

    for receiver in emails:

        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = receiver
        msg["Subject"] = "Emergency Notification"

        msg.attach(MIMEText(message, "plain"))

        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)
            server.quit()

        except Exception as e:
            print("Email error:", e)

# -----------------------------
# AI AGENTS
# -----------------------------
class EmergencyAgents:

    @staticmethod
    def triage_agent(transcript):

        prompt = f"""
You are an Emergency Triage Officer.

Analyze this paramedic transcript:

{transcript}

Return JSON format:

{{
 "Primary Medical Condition": "",
 "Severity Level": "",
 "Key Medical Vitals": ""
}}
"""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Extract structured emergency medical information."},
                {"role": "user", "content": prompt}
            ]
        )

        content = response.choices[0].message.content

        try:
            return json.loads(content)
        except:
            return {
                "Primary Medical Condition": "General",
                "Severity Level": "Unknown",
                "Key Medical Vitals": "Not detected"
            }

    @staticmethod
    def logistics_agent(triage_data, hospitals):

        condition = triage_data.get("Primary Medical Condition", "").lower()

        for h in hospitals:

            specialization = h.get("specialization", "").lower()

            if "heart" in condition and "cardiology" in specialization:
                return h

            if "burn" in condition and "burn" in specialization:
                return h

        if hospitals:
            return hospitals[0]

        return {
            "name": "General Hospital",
            "distance_min": 10,
            "phone": "Unknown"
        }

    @staticmethod
    def family_liaison_agent(hospital_name, triage_data):

        severity = triage_data.get("Severity Level", "Stable")

        prompt = f"""
Write a calm one sentence SMS to family.

Patient is being transported to {hospital_name}.
Condition severity: {severity}.
"""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}]
        )

        return response.choices[0].message.content


# -----------------------------
# LOGIN PAGE
# -----------------------------
def login_page():

    st.set_page_config(page_title="Golden Hour Login", layout="wide")

    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
        color:white;
    }

    .title {
        font-size:80px;
        font-weight:bold;
        text-align:center;
        color:#ff4b4b;
    }

    .subtitle {
        text-align:center;
        font-size:24px;
        color:white;
        margin-bottom:40px;
    }

    div.stButton > button {
        background-color:#ff4b4b;
        color:white;
        font-size:20px;
        border-radius:10px;
        padding:12px;
        width:100%;
    }

    div.stButton > button:hover {
        background-color:#ff1a1a;
    }

    </style>
    """, unsafe_allow_html=True)

    # ---------- TITLE ----------
    st.markdown('<p class="title">🚨 GOLDEN HOUR AI</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Emergency Coordination System</p>', unsafe_allow_html=True)

    # ---------- CENTER FORM ----------
    col1, col2, col3 = st.columns([2,2,2])

    with col2:

        st.markdown("### Username")
        username = st.text_input("", placeholder="Enter username")

        st.markdown("### Password")
        password = st.text_input("", type="password", placeholder="Enter password")

        login = st.button("LOGIN")

        if login:

            if username == "admin" and password == "root":

                st.session_state["logged_in"] = True
                st.success("Login successful")
                st.rerun()

            else:
                st.error("Invalid username or password")

    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# MAIN UI (YOUR PREVIOUS DESIGN)
# -----------------------------
def run_ui():

    st.set_page_config(page_title="Golden Hour AI", layout="wide")

    # ---------------- CUSTOM CSS ----------------
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
        color:white;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#141E30,#243B55);
    }

    .title {
        font-size:50px;
        font-weight:bold;
        text-align:center;
        color:#ff4b4b;
    }

    .subtitle {
        text-align:center;
        font-size:20px;
        color:#f1f1f1;
    }

    .card {
        background: rgba(255,255,255,0.15);
        backdrop-filter: blur(10px);
        padding:20px;
        border-radius:15px;
        box-shadow:0px 4px 15px rgba(0,0,0,0.4);
    }

    .triage-card {
        background: linear-gradient(135deg,#2193b0,#6dd5ed);
        padding:20px;
        border-radius:15px;
        color:black;
    }

    .hospital-card {
        background: linear-gradient(135deg,#56ab2f,#a8e063);
        padding:20px;
        border-radius:15px;
        color:black;
    }

    .alert-card {
        background: linear-gradient(135deg,#f7971e,#ffd200);
        padding:20px;
        border-radius:15px;
        color:black;
    }

    div.stButton > button {
        background-color:#ff4b4b;
        color:white;
        font-size:18px;
        border-radius:10px;
        padding:10px 20px;
    }

    div.stButton > button:hover {
        background-color:#ff1a1a;
    }

    </style>
    """, unsafe_allow_html=True)

    # ---------------- TITLE ----------------
    st.markdown('<p class="title">🚨 THE GOLDEN HOUR</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">AI Emergency Coordination System</p>', unsafe_allow_html=True)

    hospitals = load_hospital_db()
    family_db = load_family_contacts()

    # ---------------- SIDEBAR ----------------
    with st.sidebar:

        st.header("🏥 Live Hospital Status")

        for h in hospitals:
            st.markdown(
                f"""
                <div class="hospital-card">
                <b>{h['name']}</b><br>
                Beds Available: {h.get('available_beds',0)}
                </div>
                """,
                unsafe_allow_html=True
            )

    # ---------------- LAYOUT ----------------
    col1, col2 = st.columns(2)

    # INPUT PANEL
    with col1:

        st.markdown('<div class="card">', unsafe_allow_html=True)

        st.subheader("🚑 Paramedic Emergency Report")

        transcript = st.text_area(
            "Describe the emergency",
            height=220,
            placeholder="Example: Male 45 suspected heart attack BP 90/60..."
        )

        start = st.button("🚨 Start Emergency Coordination")

        st.markdown('</div>', unsafe_allow_html=True)

    # OUTPUT PANEL
    with col2:

        if start and transcript:

            progress = st.progress(0)

            st.write("🧠 Triage Agent analyzing patient...")
            triage = EmergencyAgents.triage_agent(transcript)
            progress.progress(30)

            time.sleep(1)

            st.write("📍 Logistics Agent selecting hospital...")
            hospital = EmergencyAgents.logistics_agent(triage, hospitals)
            progress.progress(60)

            time.sleep(1)

            st.write("📩 Family Liaison preparing message...")
            sms = EmergencyAgents.family_liaison_agent(
                hospital["name"], triage
            )
            progress.progress(90)

            send_email_to_children(family_db, sms)

            progress.progress(100)

            st.success("Emergency Coordination Completed")

            st.markdown(
                f"""
                <div class="triage-card">
                <h3>🧠 Triage Result</h3>
                Severity: <b>{triage.get("Severity Level")}</b><br>
                Condition: <b>{triage.get("Primary Medical Condition")}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="hospital-card">
                <h3>🏥 Hospital Selected</h3>
                Hospital: <b>{hospital["name"]}</b><br>
                Travel Time: <b>{hospital["distance_min"]} minutes</b><br>
                Phone: <b>{hospital["phone"]}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="alert-card">
                <h3>📩 Family Notification</h3>
                {sms}
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            st.info("⌛ Waiting for paramedic emergency transcript...")



# -----------------------------
# LOGIN CONTROL
# -----------------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    run_ui()
else:
    login_page()