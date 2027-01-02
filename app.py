import csv
import random
import re
import secrets as py_secrets
import hashlib
import io
import smtplib
import sqlite3
from email.message import EmailMessage
from datetime import date, datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
def ist_today():
    return datetime.now(IST).date()

import streamlit as st
import urllib.request, json as _json
import streamlit.components.v1 as components
import json

st.set_page_config(page_title="Main Character Campus", page_icon="📢", layout="wide")

try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PASSWORD = None


def send_push_alert(title, body):
    try:
        key=st.secrets.get("PUSH_ADMIN_KEY","")
        if not key: return False
        req=urllib.request.Request("https://main-character-push.onrender.com/send",data=_json.dumps({"title":title,"body":body}).encode(),headers={"Content-Type":"application/json","X-Admin-Key":key},method="POST")
        urllib.request.urlopen(req,timeout=20); return True
    except Exception: return False

def send_email_alert(recipients, subject, body):
    """Send email alerts using Streamlit secrets. Returns (sent_count, message)."""
    try:
        sender = st.secrets["EMAIL_ADDRESS"]
        app_password = st.secrets["EMAIL_APP_PASSWORD"]
    except Exception:
        return 0, "Email is in demo mode. Add EMAIL_ADDRESS and EMAIL_APP_PASSWORD in Streamlit secrets to send real emails."
    recipients = [r for r in recipients if r and not r.endswith("@example.com")]
    if not recipients:
        return 0, "No real student email addresses to alert yet."
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = sender
    msg["Bcc"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(sender, app_password)
            server.send_message(msg)
        return len(recipients), f"Email alert sent to {len(recipients)} student(s)."
    except Exception as e:
        return 0, f"Email could not be sent: {e}"


st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 45%, #312e81 100%); }
.hero {
    background: linear-gradient(90deg, #ec4899, #8b5cf6, #06b6d4);
    padding: 28px; border-radius: 24px; color: white; margin-bottom: 18px;
    box-shadow: 0 18px 40px rgba(0,0,0,0.35);
}
.hero h1 { color: white; margin: 0; font-size: 42px; }
.hero p { color: #f8fafc; font-size: 18px; margin: 6px 0 0 0; }
.card {
    background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.22);
    padding: 16px; border-radius: 18px; color: white; min-height: 92px;
}
.card b { font-size: 28px; }
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.22);
    padding: 14px; border-radius: 18px;
}
h1, h2, h3, p, label, .stMarkdown { color: #f8fafc !important; }
div[data-testid="stMetric"] * { color: #ffffff !important; }
section[data-testid="stSidebar"] { background: #f8fafc; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown { color: #0f172a !important; }
/* Alert boxes have light backgrounds, so their text must be dark */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] li,
div[data-testid="stAlert"] .stMarkdown { color: #0f172a !important; }
div[data-testid="stExpander"] p,
div[data-testid="stExpander"] li,
div[data-testid="stExpander"] summary { color: #f8fafc !important; }
div[data-testid="stExpander"] { background: rgba(255,255,255,0.08); border-radius: 14px; }
button[data-baseweb="tab"] { color: #f8fafc !important; }
div[data-testid="stRadio"] label p { color: #f8fafc !important; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] label p { color: #0f172a !important; }
input, textarea, div[data-baseweb="select"] * { color: #0f172a !important; }
/* Colourful, clear, phone-friendly */
.stApp p, .stApp li, .stApp label { font-size: 17px !important; line-height: 1.55 !important; }
div[data-testid="stCaptionContainer"] p { color: #e0e7ff !important; font-size: 15px !important; }
div[data-testid="stMetric"] { background: linear-gradient(135deg,#ec4899,#8b5cf6) !important; border: 2px solid #f9a8d4 !important; box-shadow: 0 10px 24px rgba(0,0,0,.35); }
div[data-testid="stMetricLabel"] p { color: #fff !important; font-weight: 800 !important; font-size: 16px !important; }
div[data-testid="stMetricValue"] { color: #fff !important; font-weight: 900 !important; }
div[data-testid="stMetricDelta"] { background: #fef08a !important; color: #111827 !important; border-radius: 999px; padding: 3px 10px !important; font-weight: 800 !important; }
div[data-testid="stMetricDelta"] * { color: #111827 !important; }
.card { background: linear-gradient(135deg,#06b6d4,#8b5cf6,#ec4899) !important; border: 2px solid rgba(255,255,255,.7) !important; font-weight: 700; }
.stButton button, .stFormSubmitButton button { background: linear-gradient(90deg,#ec4899,#f97316) !important; color: #fff !important; font-weight: 900 !important; font-size: 17px !important; border-radius: 14px !important; min-height: 52px; width: 100%; }
button[data-baseweb="tab"] { font-size: 17px !important; font-weight: 800 !important; }
@media (max-width: 700px) {
  .hero { padding: 20px; } .hero h1 { font-size: 32px; } .hero p { font-size: 16px; }
  div[data-testid="stMetricValue"] { font-size: 30px !important; }
  .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
}
</style>
""", unsafe_allow_html=True)



def ai_detect_category_priority(title, description):
    """Simple AI/NLP keyword detection for category and priority."""
    text = f"{title} {description}".lower()
    def has_phrase(phrase):
        return re.search(r"\b" + re.escape(phrase) + r"\b", text) is not None

    category_keywords = {
        "Government Exams": ["government exam", "ssc", "upsc", "gate", "banking exam", "railway exam", "kpsc", "defence exam"],
        "Internships": ["internship", "intern", "stipend", "summer training"],
        "Hackathons": ["hackathon", "coding challenge", "buildathon"],
        "Competitions": ["competition", "contest", "quiz", "paper presentation", "project expo"],
        "Inter-college Fest": ["inter-college fest", "interfest", "cultural fest", "tech fest", "college fest"],
        "Fees": ["fee", "fees", "payment", "pay", "scholarship", "hostel fee", "tuition"],
        "Exam": ["exam", "test", "hall ticket", "timetable", "revaluation", "practical"],
        "Placement": ["placement", "interview", "resume", "aptitude", "job"],
        "Holiday": ["holiday", "closed", "leave", "festival"],
    }

    category = "General"
    best_score = 0
    for cat, keywords in category_keywords.items():
        score = sum(1 for word in keywords if has_phrase(word))
        if score > best_score:
            best_score = score
            category = cat

    urgent_words = ["urgent", "last date", "deadline", "tomorrow", "today", "immediately", "fine"]
    important_words = ["important", "submit", "register", "apply", "meeting", "drive"]

    if any(has_phrase(word) for word in urgent_words):
        priority = "Urgent"
    elif any(has_phrase(word) for word in important_words):
        priority = "Important"
    else:
        priority = "Normal"

    return category, priority


try:
    import bcrypt
except Exception:
    bcrypt = None

def hash_password(password):
    if bcrypt is not None:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    salt = py_secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return f"pbkdf2${salt.hex()}${digest.hex()}"

def verify_password(password, stored):
    if not stored:
        return False
    if stored.startswith("$2") and bcrypt is not None:
        try:
            return bcrypt.checkpw(password.encode(), stored.encode())
        except Exception:
            return False
    if stored.startswith("pbkdf2$"):
        try:
            _, salt_hex, digest_hex = stored.split("$")
            digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 310000)
            return py_secrets.compare_digest(digest.hex(), digest_hex)
        except Exception:
            return False
    # Legacy plain SHA-256: verify once, caller upgrades hash after login
    return py_secrets.compare_digest(hashlib.sha256(password.encode()).hexdigest(), stored)


# Hosted database: Turso/libSQL when secrets are set, local SQLite fallback for development
try:
    TURSO_URL = st.secrets["TURSO_DATABASE_URL"]
    TURSO_TOKEN = st.secrets["TURSO_AUTH_TOKEN"]
except Exception:
    TURSO_URL = None
    TURSO_TOKEN = None

if TURSO_URL and TURSO_TOKEN:
    import libsql
    conn = libsql.connect(database=TURSO_URL, auth_token=TURSO_TOKEN)
else:
    conn = sqlite3.connect("notices.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS notices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    notice_date TEXT NOT NULL,
    description TEXT,
    priority TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    usn TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    branch TEXT NOT NULL,
    semester TEXT NOT NULL,
    password_hash TEXT NOT NULL
)
""")
for _sql in [
    "ALTER TABLE students ADD COLUMN email_alerts INTEGER DEFAULT 1",
    "ALTER TABLE students ADD COLUMN email_verified INTEGER DEFAULT 0",
    "ALTER TABLE students ADD COLUMN verify_token TEXT",
    "ALTER TABLE students ADD COLUMN reset_token TEXT",
    "ALTER TABLE notices ADD COLUMN attachment_name TEXT",
    "ALTER TABLE notices ADD COLUMN attachment_data BLOB",
    "ALTER TABLE notices ADD COLUMN attachment_type TEXT",
]:
    try:
        cursor.execute(_sql)
    except Exception:
        pass
cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    code TEXT NOT NULL,
    program TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS colleges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    location TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS student_progress (
    student_id INTEGER PRIMARY KEY,
    xp INTEGER DEFAULT 0,
    streak INTEGER DEFAULT 0,
    last_checkin TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS shoutouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS spin_history (
    student_id INTEGER NOT NULL,
    spin_date TEXT NOT NULL,
    reward INTEGER NOT NULL,
    UNIQUE(student_id, spin_date)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS checkin_history (
    student_id INTEGER NOT NULL,
    checkin_date TEXT NOT NULL,
    UNIQUE(student_id, checkin_date)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS notice_reads (
    student_id INTEGER NOT NULL,
    notice_id INTEGER NOT NULL,
    read_at TEXT,
    UNIQUE(student_id, notice_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS student_interests (
    student_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    UNIQUE(student_id, category)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS notice_interests (
    student_id INTEGER NOT NULL,
    notice_id INTEGER NOT NULL,
    UNIQUE(student_id, notice_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS poll_votes (
    student_id INTEGER PRIMARY KEY,
    poll_date TEXT,
    choice TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_attempts (
    student_id INTEGER NOT NULL,
    quiz_date TEXT NOT NULL,
    correct INTEGER,
    UNIQUE(student_id, quiz_date)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS team_posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    college TEXT,
    event_title TEXT,
    skill_needed TEXT,
    message TEXT,
    created_at TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS campus_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT, college TEXT, category TEXT, title TEXT, description TEXT,
    urgency TEXT, status TEXT DEFAULT 'Open', created_at TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS issue_supports (
    student_id INTEGER NOT NULL, issue_id INTEGER NOT NULL,
    UNIQUE(student_id, issue_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS lost_found (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT, item_type TEXT, item_name TEXT, location TEXT, contact_note TEXT, created_at TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS resource_posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT, subject TEXT, resource_type TEXT, title TEXT, link_or_note TEXT, created_at TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS study_buddies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT, subject TEXT, preferred_time TEXT, goal TEXT, created_at TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS mood_checkins (
    student_id INTEGER NOT NULL, checkin_date TEXT NOT NULL, mood TEXT,
    UNIQUE(student_id, checkin_date)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS saved_notices (
    student_id INTEGER NOT NULL,
    notice_id INTEGER NOT NULL,
    UNIQUE(student_id, notice_id)
)
""")
conn.commit()

# Add department column to notices if this database was created earlier
def award_xp(student_id, points):
    cursor.execute("INSERT OR IGNORE INTO student_progress (student_id, xp, streak) VALUES (?, 0, 0)", (student_id,))
    cursor.execute("UPDATE student_progress SET xp = xp + ? WHERE student_id = ?", (points, student_id))
    conn.commit()


def badge_for_xp(xp):
    if xp >= 500:
        return "👑 Campus Legend"
    if xp >= 300:
        return "🚀 Opportunity Hunter"
    if xp >= 150:
        return "🔥 Deadline Dodger"
    if xp >= 50:
        return "😎 Notice Pro"
    return "🌱 Notice Newbie"


cursor.execute("PRAGMA table_info(notices)")
notice_columns = [row[1] for row in cursor.fetchall()]
if "department" not in notice_columns:
    cursor.execute("ALTER TABLE notices ADD COLUMN department TEXT DEFAULT 'All Departments'")
    conn.commit()

cursor.execute("PRAGMA table_info(students)")
student_columns = [row[1] for row in cursor.fetchall()]
if "college" not in student_columns:
    cursor.execute("ALTER TABLE students ADD COLUMN college TEXT DEFAULT 'Akash Institute of Engineering and Technology'")
    conn.commit()

if "college" not in notice_columns:
    cursor.execute("ALTER TABLE notices ADD COLUMN college TEXT DEFAULT 'All Colleges'")
    conn.commit()

college_list = [
    ("Akash Institute of Engineering and Technology", "Devanahalli, Bengaluru"),
    ("Nitte Meenakshi Institute of Technology", "Yelahanka, Bengaluru"),
    ("Sir M Visvesvaraya Institute of Technology", "Hunasamaranahalli, Bengaluru"),
    ("REVA University", "Kattigenahalli, Bengaluru"),
    ("BMS Institute of Technology and Management", "Yelahanka, Bengaluru"),
    ("Dayananda Sagar College of Engineering", "Kumaraswamy Layout, Bengaluru"),
    ("CMR Institute of Technology", "Whitefield, Bengaluru"),
    ("Atria Institute of Technology", "Hebbal, Bengaluru"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO colleges (name, location) VALUES (?, ?)",
    college_list,
)
conn.commit()

# Akash Institute of Engineering and Technology, Devanahalli - department database
college_departments = [
    ("Artificial Intelligence and Data Science", "AD", "B.E."),
    ("Computer Science and Engineering", "CS", "B.E."),
    ("CSE (Artificial Intelligence and Machine Learning)", "AI", "B.E."),
    ("CSE (Data Science)", "DS", "B.E."),
    ("CSE (Cyber Security)", "CY", "B.E."),
    ("Information Science and Engineering", "IS", "B.E."),
    ("Electronics and Communication Engineering", "EC", "B.E."),
    ("Mechanical Engineering", "ME", "B.E."),
    ("Master of Business Administration", "MBA", "MBA"),
    ("Master of Computer Applications", "MCA", "MCA"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO departments (name, code, program) VALUES (?, ?, ?)",
    college_departments,
)
conn.commit()


# Demo accounts removed from live app for security
cursor.execute("DELETE FROM students WHERE email LIKE '%@example.com' OR usn LIKE 'DEMO%'")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM notices")
if cursor.fetchone()[0] < 30:
    sample_notices = [
        ("Semester exam timetable released", "Exam", "2027-01-04", "Check the notice board and student portal for your exam dates.", "Urgent"),
        ("Backlog exam hall tickets", "Exam", "2027-01-02", "Collect hall tickets from the exam section.", "Urgent"),
        ("Internal assessment test 1", "Exam", "2027-01-12", "IA test 1 starts for all branches.", "Important"),
        ("Practical exam schedule", "Exam", "2027-01-18", "Practical exams will be held in the respective labs.", "Important"),
        ("Revaluation application", "Exam", "2027-01-25", "Apply for revaluation before the last date.", "Normal"),
        ("Exam fee last date", "Fees", "2027-01-03", "Pay exam fees before the deadline to avoid fine.", "Urgent"),
        ("Tuition fee installment", "Fees", "2027-01-10", "Second installment of tuition fee is due.", "Important"),
        ("Hostel fee payment", "Fees", "2027-01-15", "Hostel students must pay the hostel fee.", "Important"),
        ("Bus pass renewal", "Fees", "2027-01-20", "Renew your college bus pass for this semester.", "Normal"),
        ("Scholarship documents", "Fees", "2027-01-08", "Submit scholarship documents to the office.", "Urgent"),
        ("Placement drive", "Placement", "2027-01-10", "Placement drive for final year students in the seminar hall.", "Important"),
        ("Aptitude training", "Placement", "2027-01-06", "Aptitude training session for placement preparation.", "Normal"),
        ("Resume submission", "Placement", "2027-01-07", "Submit your updated resume to the placement cell.", "Important"),
        ("Mock interview", "Placement", "2027-01-14", "Mock interviews will be conducted for registered students.", "Normal"),
        ("Internship applications", "Placement", "2027-01-16", "Apply for internships through the placement portal.", "Important"),
        ("New Year holiday", "Holiday", "2027-01-01", "College will remain closed for New Year.", "Normal"),
        ("Makar Sankranti holiday", "Holiday", "2027-01-15", "College will remain closed for Makar Sankranti.", "Normal"),
        ("Republic Day", "Holiday", "2027-01-26", "Flag hoisting at 8 AM. All students must attend.", "Normal"),
        ("Library book return", "General", "2027-01-05", "Return overdue library books to avoid fine.", "Important"),
        ("ID card renewal", "General", "2027-01-09", "Renew your student ID card at the office.", "Normal"),
        ("Innovation exhibition", "General", "2027-01-11", "Innovation exhibition for student projects.", "Important"),
        ("Hackathon registration", "General", "2027-01-13", "Register your team for the college hackathon.", "Normal"),
        ("Sports day", "General", "2027-01-19", "Annual sports day events on the college ground.", "Normal"),
        ("Blood donation camp", "General", "2027-01-21", "Blood donation camp in the college auditorium.", "Normal"),
        ("Parent teacher meeting", "General", "2027-01-23", "Parent teacher meeting for all branches.", "Important"),
        ("Workshop on AI", "General", "2027-01-24", "One day workshop on Artificial Intelligence.", "Normal"),
        ("Project submission", "General", "2027-01-27", "Submit your project report to your guide.", "Urgent"),
        ("Attendance shortage list", "General", "2027-01-28", "Students with low attendance must meet their mentor.", "Important"),
        ("Semester registration", "General", "2027-02-01", "Register for the new semester courses.", "Important"),
        ("College fest auditions", "General", "2027-02-03", "Auditions for cultural events in the auditorium.", "Normal"),
    ]
    cursor.executemany(
        "INSERT INTO notices (title, category, notice_date, description, priority) VALUES (?, ?, ?, ?, ?)",
        sample_notices,
    )
    conn.commit()


# Extra opportunity notices: government exams, internships, hackathons, competitions and fests
cursor.execute("""
SELECT COUNT(*) FROM notices
WHERE category IN ('Government Exams', 'Internships', 'Hackathons', 'Competitions', 'Inter-college Fest')
""")
if cursor.fetchone()[0] == 0:
    opportunity_notices = [
        ("GATE exam application reminder", "Government Exams", "2027-01-20", "Students planning M.Tech or PSU jobs should check GATE eligibility and application dates.", "Important"),
        ("SSC CGL notification", "Government Exams", "2027-02-05", "SSC CGL applications for government jobs. Check official notification before applying.", "Important"),
        ("Banking exam preparation session", "Government Exams", "2027-01-18", "Free guidance session for IBPS and SBI banking exams.", "Normal"),
        ("Railway recruitment alert", "Government Exams", "2027-02-10", "Railway recruitment notification for eligible students. Verify details on the official website.", "Important"),
        ("KPSC exam awareness program", "Government Exams", "2027-01-25", "Session on Karnataka Public Service Commission exams and preparation strategy.", "Normal"),
        ("UPSC civil services guidance", "Government Exams", "2027-02-15", "Introductory guidance for UPSC aspirants.", "Normal"),
        ("AI internship applications open", "Internships", "2027-01-15", "Apply for AI and Data Science internships with resume and GitHub profile.", "Important"),
        ("Web development internship", "Internships", "2027-01-22", "Internship opportunity for students with HTML, CSS and JavaScript basics.", "Normal"),
        ("Data analytics internship", "Internships", "2027-01-28", "Work on dashboards, Excel and Python data analysis projects.", "Important"),
        ("Summer internship registration", "Internships", "2027-02-01", "Register for summer internships through the placement cell.", "Important"),
        ("Machine learning internship", "Internships", "2027-02-08", "Internship for students interested in ML models and real datasets.", "Normal"),
        ("Cloud computing internship", "Internships", "2027-02-12", "Learn cloud deployment and DevOps basics during the internship.", "Normal"),
        ("National level hackathon", "Hackathons", "2027-01-30", "Form a team of 4 and register for the 24-hour hackathon.", "Important"),
        ("Smart India Hackathon guidance", "Hackathons", "2027-02-03", "Guidance session for Smart India Hackathon problem statements.", "Important"),
        ("AI hackathon challenge", "Hackathons", "2027-02-14", "Build an AI solution for a real-world problem in 24 hours.", "Normal"),
        ("Coding hackathon for beginners", "Hackathons", "2027-01-17", "Beginner-friendly coding hackathon with mentors.", "Normal"),
        ("Web app hackathon", "Hackathons", "2027-02-20", "Build and present a working web application.", "Normal"),
        ("Project competition", "Competitions", "2027-01-26", "Present your innovative project and win prizes.", "Important"),
        ("Paper presentation competition", "Competitions", "2027-02-06", "Submit your technical paper abstract before the deadline.", "Important"),
        ("Quiz competition", "Competitions", "2027-01-21", "Inter-department quiz competition in the seminar hall.", "Normal"),
        ("Coding competition", "Competitions", "2027-02-09", "Competitive programming contest for all branches.", "Normal"),
        ("Poster presentation competition", "Competitions", "2027-02-16", "Design a poster on emerging technology trends.", "Normal"),
        ("Startup idea competition", "Competitions", "2027-02-22", "Pitch your startup idea to judges and mentors.", "Important"),
        ("Inter-college tech fest", "Inter-college Fest", "2027-02-18", "Technical events, workshops and competitions with other colleges.", "Important"),
        ("Inter-college cultural fest", "Inter-college Fest", "2027-02-25", "Dance, music, fashion walk and cultural events.", "Normal"),
        ("Interfest sports meet", "Inter-college Fest", "2027-02-27", "Inter-college sports competitions for registered teams.", "Normal"),
        ("Inter-college project expo", "Inter-college Fest", "2027-03-02", "Showcase your project to students and faculty from other colleges.", "Important"),
        ("Inter-college gaming fest", "Inter-college Fest", "2027-03-05", "Esports and gaming events for college teams.", "Normal"),
        ("Inter-college innovation fest", "Inter-college Fest", "2027-03-08", "Innovation, startup and research showcase with partner colleges.", "Important"),
    ]
    cursor.executemany(
        """
        INSERT INTO notices (title, category, notice_date, description, priority, department, college)
        VALUES (?, ?, ?, ?, ?, 'All Departments', 'All Colleges')
        """,
        opportunity_notices,
    )
    conn.commit()

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False
if "student" not in st.session_state:
    st.session_state.student = None

st.markdown("""
<div class="hero">
<h1>✨ Main Character Campus</h1>
<p>Akash Institute of Engineering and Technology, Devanahalli</p>
<p>Exams • Fees • Placements • Government Exams • Internships • Hackathons • Competitions • Inter-college Fests</p>
<p><b>Notices, grades, skills, resume, comeback — be the main character of your campus life.</b></p>
<p style="font-size:20px;font-weight:900">✨ Created by Amrutha ✨</p>
</div>
""", unsafe_allow_html=True)

with st.expander("College Database - Departments"):
    st.write("**Akash Institute of Engineering and Technology**")
    st.write("Prasannahalli Main Road, near Kempegowda International Airport, Devanahalli, Bengaluru - 562110")
    st.write("Affiliated to Visvesvaraya Technological University (VTU)")
    cursor.execute("""
        SELECT d.name, d.code, d.program, COUNT(s.id)
        FROM departments d
        LEFT JOIN students s ON s.branch = d.name
        GROUP BY d.id
        ORDER BY d.program, d.name
    """)
    for dept_name, dept_code, dept_program, student_count in cursor.fetchall():
        st.write(f"- **{dept_name}** ({dept_code}) - {dept_program} - Registered students: {student_count}")
    st.write("**Connected Colleges**")
    cursor.execute("""
        SELECT c.name, c.location, COUNT(s.id)
        FROM colleges c
        LEFT JOIN students s ON s.college = c.name
        GROUP BY c.id
        ORDER BY c.name
    """)
    for college_name, college_location, college_student_count in cursor.fetchall():
        st.write(f"- **{college_name}** - {college_location} - Students: {college_student_count}")

# ---------- Dashboard ----------
cursor.execute("SELECT title, category, notice_date, description, priority FROM notices")
all_notices = cursor.fetchall()
today = ist_today()

total_notices = len(all_notices)
urgent_notices = sum(1 for n in all_notices if n[4] == "Urgent")
upcoming_notices = 0
for n in all_notices:
    try:
        d = datetime.strptime(n[2], "%Y-%m-%d").date()
        if 0 <= (d - today).days <= 7:
            upcoming_notices += 1
    except ValueError:
        pass

cursor.execute("SELECT COUNT(*) FROM students")
registered_students = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM colleges")
total_colleges = cursor.fetchone()[0]

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Notices", total_notices)
col2.metric("Urgent Notices", urgent_notices)
col3.metric("Next 7 Days", upcoming_notices)
col4.metric("Registered Students", registered_students)
col5.metric("Colleges", total_colleges)


# ---------- User-friendly start here ----------
st.subheader("👋 Start Here — 3 Easy Steps")
s1,s2,s3 = st.columns(3)
s1.markdown('<div class="card">1️⃣<br><b>Register</b><br>Sidebar → Register<br>1 minute only</div>', unsafe_allow_html=True)
s2.markdown('<div class="card">2️⃣<br><b>Enable Alerts</b><br>Tap Enable Phone Alerts<br>Urgent will ring</div>', unsafe_allow_html=True)
s3.markdown('<div class="card">3️⃣<br><b>Daily Check-in</b><br>Study, code, apply, walk<br>Build your streak</div>', unsafe_allow_html=True)
st.caption("New student? Do only Step 1 today. No confusion, no payment, no spam.")

# ---------- Phone alarm-style urgent alert ----------
st.subheader("🚨 Urgent Notice Alarm")
urgent_titles = [n[0] for n in all_notices if n[4] == "Urgent"][:3]
if urgent_notices:
    st.error(f"⏰ {urgent_notices} URGENT notice(s) need attention: " + " • ".join(urgent_titles))
else:
    st.success("No urgent notices right now. Peaceful campus. 😌")
st.caption("Tap Enable Phone Alerts once. Your phone/browser will ask permission. Then urgent notices can ring like an alarm, vibrate, and show a notification while this app is open.")
alarm_payload = json.dumps({"count": urgent_notices, "titles": urgent_titles})
components.html(f"""
<div style="font-family:sans-serif;display:flex;gap:10px;flex-wrap:wrap">
  <button id="enableBtn" style="background:#e11d48;color:white;border:0;padding:14px 18px;border-radius:14px;font-size:16px;font-weight:700;cursor:pointer">🔔 Enable Phone Alerts</button>
  <button id="testBtn" style="background:#111827;color:white;border:0;padding:14px 18px;border-radius:14px;font-size:16px;font-weight:700;cursor:pointer">⏰ Test Alarm</button>
  <button id="stopBtn" style="background:white;color:#111827;border:2px solid #111827;padding:14px 18px;border-radius:14px;font-size:16px;font-weight:700;cursor:pointer">Stop</button>
</div>
<p id="msg" style="font-family:sans-serif;color:#374151"></p>
<script>
const data = {alarm_payload};
let ctx=null, timer=null, enabled=false;
function beep(){{
  try{{
    ctx = ctx || new (window.AudioContext||window.webkitAudioContext)();
    const o=ctx.createOscillator(), g=ctx.createGain();
    o.type='sine'; o.frequency.value=880; g.gain.value=0.25;
    o.connect(g); g.connect(ctx.destination); o.start();
    setTimeout(()=>{{o.frequency.value=660;}},180);
    setTimeout(()=>o.stop(),360);
  }}catch(e){{}}
  if(navigator.vibrate) navigator.vibrate([300,120,300,120,500]);
}}
function ring(times=5){{
  stopRing(); let n=0; beep();
  timer=setInterval(()=>{{ n++; if(n>=times) stopRing(); else beep(); }},700);
}}
function stopRing(){{ if(timer) clearInterval(timer); timer=null; if(navigator.vibrate) navigator.vibrate(0); }}
function notify(){{
  const body = data.count ? data.titles.join(' • ') : 'No urgent notices right now.';
  if('Notification' in window && Notification.permission==='granted'){{
    new Notification('🚨 Smart Notice Alert', {{body: body, tag:'smart-notice-urgent'}});
  }}
}}
document.getElementById('enableBtn').onclick = async () => {{
  enabled=true;
  if('Notification' in window && Notification.permission==='default') await Notification.requestPermission();
  document.getElementById('msg').textContent = 'Alerts enabled. Urgent notices will ring while this app is open.';
  if(data.count>0) {{ ring(5); notify(); }}
}};
document.getElementById('testBtn').onclick = () => {{ ring(5); notify(); }};
document.getElementById('stopBtn').onclick = stopRing;
</script>
""", height=120)


# ---------- Real job market + comeback tracker ----------
st.subheader("💼 Real Job Market Reality — Why This App Exists")
st.write("For students who feel stuck, back-year students, and freshers restarting. Real data, no fake motivation.")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Youth unemployment", "14.7%", "ages 15-29, Oct 2026")
m2.metric("Urban youth", "18.3%", "cities, Oct 2026")
m3.metric("AI/ML hiring", "+29%", "Naukri, 2026")
m4.metric("Fresher hiring", "+8%", "Naukri, 2026")
st.caption("Sources: PLFS Monthly Bulletin Oct 2026 (MoSPI) and Naukri JobSpeak Year-End 2026. IT services hiring was flat/down while AI/ML grew — skills matter more than only a degree.")
st.warning("LinkedIn tip: 'Entry level' filter alone shows many senior jobs. Always search with words: fresher, graduate trainee, junior, associate software engineer, intern.")
role = st.selectbox("I want to become", ["AI Engineer", "Data Analyst", "Software Engineer", "ML Engineer"], key="dream_role")
st.code(f'LinkedIn / Naukri search: "{role}" fresher OR "graduate trainee" OR junior OR intern Bengaluru', language="text")
st.write("**🔁 Comeback Tracker — today’s small step**")
c1, c2, c3, c4 = st.columns(4)
done_study = c1.checkbox("Studied 30 min")
done_code = c2.checkbox("Coded / project")
done_apply = c3.checkbox("Applied / saved 1 opportunity")
done_health = c4.checkbox("Walk / workout")
comeback_score = sum([done_study, done_code, done_apply, done_health]) * 25
st.progress(comeback_score / 100, text=f"Comeback score today: {comeback_score}%")
if comeback_score == 100:
    st.success("Full comeback day. This is how years change. 🔥")
elif comeback_score > 0:
    st.info("Started. That counts. One more small step today.")
else:
    st.write("No shame. Restart with just 10 minutes.")


# ---------- Free grades + skills tracker ----------
st.subheader("🎓 Free Grade & Skill Tracker — ₹0 Roadmap")
st.write("No paid course needed to start. Track backlogs, grades and job skills here. Free resources only.")
g1, g2 = st.columns(2)
with g1:
    st.write("**📚 Grade / Backlog Tracker**")
    backlog_subject = st.text_input("Backlog / weak subject", placeholder="Example: M3, TOC", key="backlog_subject")
    target_marks = st.slider("Target marks", 40, 100, 70, key="target_marks")
    studied_today = st.checkbox("Studied this subject today (30 min)")
    pyq_done = st.checkbox("Solved previous-year questions")
    formula_done = st.checkbox("Revised formulas / key points")
    grade_score = sum([studied_today, pyq_done, formula_done]) * 33 + (1 if studied_today and pyq_done and formula_done else 0)
    st.progress(min(grade_score,100)/100, text=f"Grade progress today: {min(grade_score,100)}% → target {target_marks} marks")
with g2:
    st.write("**🧑‍💻 Job Skill Tracker (Free)**")
    skill = st.selectbox("Skill this week", ["Python", "SQL", "DSA", "Data Analytics", "Machine Learning", "Git & GitHub", "English Speaking"], key="free_skill")
    skill_hours = st.number_input("Hours studied this week", min_value=0.0, max_value=40.0, value=0.0, step=0.5, key="skill_hours")
    built_something = st.checkbox("Built / coded something, not only watched videos")
    st.progress(min(skill_hours/10,1.0), text=f"{skill}: {skill_hours}/10 hours this week")
    if built_something:
        st.success("Builder mode ON. Projects beat certificates.")
st.write("**🆓 Free roadmap**")
st.write("- Python: freeCodeCamp / CS50P • SQL: SQLBolt • DSA: Striver sheet (free) • ML: Andrew Ng free previews + Kaggle Learn • Git: GitHub Skills • English: daily speaking practice in this app")
st.caption("Rule: 2-3 hours/day. 1 hour subject/backlog + 1 hour skill + 30 min project/English. Consistency > paid courses.")


# ---------- Resume builder + real domains database ----------
st.subheader("📄 Resume Builder + Real Domains Database")
domains_db = {
    "AI / ML": {"roles": "AI Engineer, ML Engineer, Data Scientist", "skills": "Python, SQL, ML, Deep Learning, Git", "free": "Kaggle Learn, Andrew Ng, fast.ai", "project": "Main Character Campus, prediction app"},
    "Data Analytics": {"roles": "Data Analyst, BI Analyst", "skills": "Excel, SQL, Python, Power BI/Tableau", "free": "SQLBolt, Kaggle, Maven Analytics free", "project": "Sales dashboard, student performance analysis"},
    "Web Development": {"roles": "Frontend, Backend, Full-stack Developer", "skills": "HTML, CSS, JavaScript, React, Node/Python", "free": "freeCodeCamp, The Odin Project", "project": "College notice website, portfolio site"},
    "Cloud / DevOps": {"roles": "Cloud Associate, DevOps Trainee", "skills": "Linux, AWS/Azure basics, Docker, Git", "free": "AWS Skill Builder free, Microsoft Learn", "project": "Deploy app on cloud with CI/CD"},
    "Cyber Security": {"roles": "SOC Analyst, Security Trainee", "skills": "Networking, Linux, Python, SIEM basics", "free": "TryHackMe free rooms, Cisco NetAcad", "project": "Password strength checker, log analyzer"},
    "Government Exams": {"roles": "SSC, Banking, Railways, State PSC", "skills": "Aptitude, Reasoning, English, GK", "free": "Official notifications, previous papers", "project": "Daily mock tracker in this app"},
}
domain = st.selectbox("Choose your domain", list(domains_db.keys()), key="domain_choice")
d = domains_db[domain]
st.write(f"**Roles:** {d['roles']}")
st.write(f"**Skills needed:** {d['skills']}")
st.write(f"**Free learning:** {d['free']}")
st.write(f"**Project idea:** {d['project']}")
with st.form("resume_form"):
    r_name = st.text_input("Full name")
    r_role = st.text_input("Target role", value=d['roles'].split(',')[0])
    r_email = st.text_input("Email")
    r_phone = st.text_input("Phone")
    r_college = st.text_input("College", value="Akash Institute of Engineering and Technology, Devanahalli")
    r_degree = st.text_input("Degree", value="B.E. Artificial Intelligence and Data Science")
    r_skills = st.text_area("Skills (comma separated)", value=d['skills'])
    r_project = st.text_area("Project", value="Main Character Campus — Python, Streamlit, SQLite. Urgent alerts, email alerts, student tracking, comeback tracker.")
    r_github = st.text_input("GitHub link")
    make_resume = st.form_submit_button("Build My Resume")
if make_resume:
    resume_text = f"""{r_name}
{r_role}
Email: {r_email} | Phone: {r_phone}
GitHub: {r_github}

EDUCATION
{r_degree}
{r_college}

SKILLS
{r_skills}

PROJECT
{r_project}

DOMAIN FOCUS
{domain}: {d['roles']}
Free learning path followed: {d['free']}
"""
    st.text_area("Your resume (copy / download)", resume_text, height=320)
    st.download_button("Download Resume (.txt)", resume_text, file_name="resume.txt", mime="text/plain")
    st.success("Resume ready. Next: add real project links and apply daily.")


# ---------- Main Character Campus ideas board ----------
st.subheader("💡 Build Ideas — Main Character Campus")
ideas = [
    ("🚨 Urgent Alarm", "Phone-style ring + vibrate for urgent notices", "Built"),
    ("🔁 Comeback Mode", "Back-year / restart students daily score", "Built"),
    ("🎓 Grade Tracker", "Backlog subjects, target marks, PYQ checklist", "Built"),
    ("🧑‍💻 Skill Tracker", "Free roadmap, hours, project proof", "Built"),
    ("📄 Resume Builder", "Domain-based resume download", "Built"),
    ("💼 Job Reality", "Real unemployment + Naukri/LinkedIn data", "Built"),
    ("👥 Study Buddy Match", "Match by subject, semester, goal", "Next"),
    ("🏆 College Leaderboard", "Streaks, XP, comeback champions", "Next"),
    ("📱 WhatsApp Alerts", "Urgent notice on WhatsApp", "Next"),
    ("🤖 AI Study Plan", "Personal plan from backlog + target date", "Next"),
    ("💸 Free vs Pro", "Free for students, Pro for colleges/admin reports", "Business"),
    ("🏫 Sell to Colleges", "Admin dashboard, read tracking, reports", "Business"),
]
for title, desc, status in ideas:
    st.write(f"**{title}** — {desc}  •  _{status}_")
st.caption("Built by Amrutha, for students restarting. Main character energy, real tracking.")


# ---------- Why should I use this app? ----------
st.subheader("🤔 Why should I use Main Character Campus?")
st.write("**Because college life is chaos, and this app keeps you in control — free.**")
w1,w2,w3 = st.columns(3)
w1.markdown('<div class="card">🚨<br><b>Never miss urgent</b><br>Exam, fees, placement alerts ring like an alarm</div>', unsafe_allow_html=True)
w2.markdown('<div class="card">🔁<br><b>Comeback daily</b><br>Backlogs, grades, skills tracked in small steps</div>', unsafe_allow_html=True)
w3.markdown('<div class="card">💼<br><b>Real job ready</b><br>Resume, domains, free roadmap, real market data</div>', unsafe_allow_html=True)
st.write("Other apps show notices. **Main Character Campus helps you restart, track, and become job-ready — without paying ₹1.**")
st.success("For the student who feels behind: you are not late. You are the main character. Start today.")


st.write("**Instagram / YouTube vs Main Character Campus**")
st.write("- Insta/YouTube: watch motivation, scroll, forget tomorrow")
st.write("- Main Character Campus: your notices, your backlog, your skill hours, your resume, your daily score — tracked")
st.write("- Content gives information. This app gives action + tracking + alarm.")
st.caption("Watch less. Do one small step. Track it. Repeat.")

st.subheader("🔥 Student Dashboard")
st.write("Your daily campus feed: deadlines, opportunities and trending categories.")

cursor.execute("SELECT category, COUNT(*) FROM notices GROUP BY category ORDER BY COUNT(*) DESC")
category_counts = cursor.fetchall()
category_data = {row[0]: row[1] for row in category_counts}

opportunity_categories = ["Government Exams", "Internships", "Hackathons", "Competitions", "Inter-college Fest"]
opp_cols = st.columns(len(opportunity_categories))
opp_icons = {"Government Exams": "🏛️", "Internships": "🧑‍💻", "Hackathons": "💻", "Competitions": "🏆", "Inter-college Fest": "🎪"}
for col, cat in zip(opp_cols, opportunity_categories):
    col.markdown(f'<div class="card">{opp_icons[cat]}<br><b>{category_data.get(cat, 0)}</b><br>{cat}</div>', unsafe_allow_html=True)

left, right = st.columns(2)
with left:
    st.write("**📊 Notices by Category**")
    st.bar_chart(category_data)
with right:
    st.write("**🎓 Students by College**")
    cursor.execute("""
        SELECT c.name, COUNT(s.id)
        FROM colleges c LEFT JOIN students s ON s.college = c.name
        GROUP BY c.id ORDER BY COUNT(s.id) DESC
    """)
    college_data = {row[0].replace(" Institute of Technology", "").replace(" Institute of Engineering and Technology", ""): row[1] for row in cursor.fetchall()}
    st.bar_chart(college_data)

st.write("**⏰ Upcoming Deadlines**")
cursor.execute("""
    SELECT title, category, notice_date, priority
    FROM notices
    WHERE notice_date >= date('now')
    ORDER BY notice_date ASC
    LIMIT 5
""")
for title, category, notice_date, priority in cursor.fetchall():
    try:
        d = datetime.strptime(notice_date, "%Y-%m-%d").date()
        days_left = (d - today).days
        when = "Today" if days_left == 0 else "Tomorrow" if days_left == 1 else f"{days_left} days left"
    except ValueError:
        when = ""
    st.write(f"- **{title}** — {category} — {notice_date} ({when}) — {priority}")

st.info("💡 Daily student tip: Check urgent notices first, save opportunities you like, and come back daily so you never miss internships, hackathons or exam deadlines.")

# ---------- Funny + useful engagement layer (research-based gamification) ----------
funny_lines = [
    "POV: The notice board saw you ignoring it. It is judging you silently. 👀",
    "Your future self called. They said: please read the deadline notice today. 📞",
    "Ignoring notices is free. Missing internships is expensive. 💸",
    "That one friend who says 'bro, when is the exam?' — do not be that friend. 😭",
    "Deadlines do not chase you. They wait quietly and then attack. ⏰",
    "You opened Instagram 47 times today. One notice check will not hurt. 📱",
    "FOMO is real: someone from another college already applied. 🚀",
]
st.warning(funny_lines[today.toordinal() % len(funny_lines)])
st.write(f"**FOMO Meter:** {urgent_notices} urgent notices are waiting. Smart students check before group chat panic starts.")

if st.session_state.student is not None:
    sid = st.session_state.student[0]
    cursor.execute("INSERT OR IGNORE INTO student_progress (student_id, xp, streak) VALUES (?, 0, 0)", (sid,))
    conn.commit()
    cursor.execute("SELECT xp, streak, last_checkin FROM student_progress WHERE student_id = ?", (sid,))
    xp, streak, last_checkin = cursor.fetchone()
    level = xp // 100 + 1
    st.subheader(f"🎮 Your Campus Game — Level {level} • {badge_for_xp(xp)}")
    g1, g2, g3 = st.columns(3)
    g1.metric("XP Points", xp)
    g2.metric("Daily Streak 🔥", streak)
    cursor.execute("SELECT COUNT(*) FROM notice_reads WHERE student_id = ?", (sid,))
    g3.metric("Notices Read ✅", cursor.fetchone()[0])
    st.progress((xp % 100) / 100, text=f"{xp % 100}/100 XP to Level {level + 1}")
    if last_checkin == today.isoformat():
        st.success("Daily check-in done. Streak protected. Your future self is proud. 😎")
    else:
        if st.button("🔥 Daily Check-in (+10 XP)"):
            yesterday = date.fromordinal(today.toordinal() - 1).isoformat()
            new_streak = streak + 1 if last_checkin == yesterday else 1
            cursor.execute(
                "UPDATE student_progress SET xp = xp + 10, streak = ?, last_checkin = ? WHERE student_id = ?",
                (new_streak, today.isoformat(), sid),
            )
            cursor.execute("INSERT OR IGNORE INTO checkin_history (student_id, checkin_date) VALUES (?, ?)", (sid, today.isoformat()))
            conn.commit()
            st.balloons()
            st.rerun()
else:
    st.info("🎮 Login as a student to earn XP, build a daily streak, unlock badges and climb the leaderboard. Reading notices finally pays you back.")


# ---------- Daily updates + streak excitement ----------
st.subheader("🔥 Streak Arena — Come Back Every Day")
st.write("Small daily wins, big campus energy. Check in, read one notice, finish one mission, protect your streak. Miss a day? Comeback bonus is waiting, no guilt, only glow-up.")
if st.session_state.student is not None:
    sid3 = st.session_state.student[0]
    cursor.execute("SELECT xp, streak, last_checkin FROM student_progress WHERE student_id = ?", (sid3,))
    xp3, streak3, last3 = cursor.fetchone()
    # 7 day calendar
    cursor.execute("SELECT checkin_date FROM checkin_history WHERE student_id = ?", (sid3,))
    checked_days = {r[0] for r in cursor.fetchall()}
    if last3:
        checked_days.add(last3)
    week_cols = st.columns(7)
    for i in range(6, -1, -1):
        d = date.fromordinal(today.toordinal() - i)
        label = d.strftime("%a")
        icon = "🔥" if d.isoformat() in checked_days else ("⏳" if i == 0 else "⚪")
        week_cols[6 - i].metric(label, icon)
    # milestones
    milestones = [(3, "🌱 3-Day Starter"), (7, "🔥 7-Day Fire"), (14, "🚀 14-Day Rocket"), (30, "👑 30-Day Campus Legend")]
    next_milestone = next((m for m in milestones if streak3 < m[0]), None)
    if next_milestone:
        st.progress(min(streak3 / next_milestone[0], 1.0), text=f"{streak3}/{next_milestone[0]} days to {next_milestone[1]}")
    else:
        st.success("👑 30-Day Campus Legend unlocked. Absolute main-character energy.")
    # daily missions
    cursor.execute("SELECT COUNT(*) FROM notice_reads WHERE student_id = ? AND read_at = ?", (sid3, today.isoformat()))
    read_today = cursor.fetchone()[0] > 0
    cursor.execute("SELECT COUNT(*) FROM quiz_attempts WHERE student_id = ? AND quiz_date = ?", (sid3, today.isoformat()))
    quiz_today = cursor.fetchone()[0] > 0
    missions = [
        ("🔥 Daily check-in", last3 == today.isoformat(), "+10 XP"),
        ("✅ Read 1 notice and tap Got it", read_today, "+5 XP"),
        ("🧠 Finish Daily Quiz", quiz_today, "+10 XP"),
    ]
    done_count = sum(1 for _, done, _ in missions if done)
    st.write(f"**🎯 Today's Missions — {done_count}/3 done**")
    for name, done, reward in missions:
        st.write(f"{'✅' if done else '⬜'} {name} ({reward})")
    if done_count == 3:
        st.success("🎉 All missions done today. Streak protected, brain upgraded, notices defeated.")
    elif last3 != today.isoformat() and streak3 > 0:
        st.warning(f"⚠️ Your {streak3}-day streak is waiting. One tap check-in protects it.")
else:
    st.info("Login as a student to see your 7-day streak calendar, milestones and daily missions.")

st.write("**🏆 Streak Leaderboard — Most Consistent Students**")
cursor.execute("""
    SELECT s.name, s.college, p.streak, p.xp
    FROM student_progress p JOIN students s ON s.id = p.student_id
    ORDER BY p.streak DESC, p.xp DESC LIMIT 5
""")
for i, r in enumerate(cursor.fetchall()):
    st.write(f"{i+1}. **{r[0]}** — 🔥 {r[2]} day streak — {r[3]} XP — {r[1]}")

st.subheader("📰 Daily Campus Updates")
st.write("Your 30-second morning update. No scrolling 200 group messages.")
cursor.execute("""
    SELECT title, category, notice_date, priority FROM notices
    WHERE notice_date BETWEEN date('now') AND date('now', '+7 days')
    ORDER BY notice_date ASC LIMIT 5
""")
daily_rows = cursor.fetchall()
if daily_rows:
    for title, category, ndate, priority in daily_rows:
        st.write(f"- **{ndate}** • {category} • {title} • {priority}")
else:
    st.caption("No deadlines in the next 7 days. Peaceful campus era.")
st.caption("📧 Students with email alerts ON get new-notice emails automatically. Admin can also send a daily digest from the sidebar.")

st.subheader("🏆 Campus Leaderboard")
cursor.execute("""
    SELECT s.name, s.college, s.branch, p.xp, p.streak
    FROM student_progress p
    JOIN students s ON s.id = p.student_id
    ORDER BY p.xp DESC
    LIMIT 10
""")
leader_rows = cursor.fetchall()
st.dataframe(
    [
        {"Rank": i + 1, "Student": r[0], "College": r[1], "Branch": r[2], "XP": r[3], "Streak": r[4], "Badge": badge_for_xp(r[3])}
        for i, r in enumerate(leader_rows)
    ],
    width="stretch",
)

with st.expander("🔬 Why this works — research behind the project"):
    st.write("Students ignore notices when everything looks urgent and nothing feels personal. This system fixes that with priority levels, college/department targeting, deadline countdowns and read confirmation.")
    st.write("Gamification research shows points, badges, leaderboards and challenges can increase learner engagement and motivation when rewards are tied to useful actions, not just opening the app.")
    st.write("So here XP is earned only for useful actions: daily check-in, marking notices as read, and saving opportunities. Funny nudges bring students back, but the real value is never missing exams, fees, internships, hackathons and fests.")
    st.write("References: Smirani & Yamani (2024), Electronic Journal of e-Learning; Sailer & Homner (2020), gamification meta-analysis; research on notification fatigue and targeted deadline reminders in higher education.")



with st.expander("🤖 AI Classifier Lab — Keyword vs TF-IDF (project report result)"):
    st.write("Labelled mini-dataset comparison. Keyword method is the live detector; TF-IDF centroid is the trained baseline. For the final report, expand this labelled set and also try TF-IDF + Logistic Regression with scikit-learn.")
    labelled = [
        ("Exam fee last date tomorrow", "Fees"), ("Semester exam timetable released", "Exam"),
        ("Internal assessment timetable", "Exam"), ("Latest library rules", "General"),
        ("Define your project title", "General"), ("AI internship applications open", "Internships"),
        ("National hackathon registration", "Hackathons"), ("Placement drive for final year", "Placement"),
        ("GATE government exam notification", "Government Exams"), ("Inter-college fest auditions", "Inter-college Fest"),
        ("Coding competition finals", "Competitions"), ("College holiday tomorrow", "Holiday"),
        ("Scholarship fee documents submit", "Fees"), ("Mock interview placement training", "Placement"),
        ("Data science intern stipend", "Internships"), ("Practical exam schedule", "Exam"),
    ]
    import math
    from collections import Counter, defaultdict
    def tokens(t):
        return re.findall(r"[a-z]+", t.lower())
    docs = [tokens(t) for t, _ in labelled]
    df = Counter()
    for d in docs:
        df.update(set(d))
    def tfidf(d):
        c = Counter(d); total = max(len(d), 1)
        return {w: (n / total) * (math.log((1 + len(docs)) / (1 + df[w])) + 1) for w, n in c.items()}
    centroids = defaultdict(Counter); counts = Counter()
    for (text_label, label), d in zip(labelled, docs):
        counts[label] += 1
        for w, v in tfidf(d).items():
            centroids[label][w] += v
    for label in centroids:
        for w in centroids[label]:
            centroids[label][w] /= counts[label]
    def tfidf_predict(text_label):
        vec = tfidf(tokens(text_label)); best, best_score = "General", -1
        for label, cent in centroids.items():
            score = sum(vec.get(w, 0) * cent.get(w, 0) for w in vec)
            if score > best_score:
                best, best_score = label, score
        return best
    kw_correct = sum(1 for t, y in labelled if ai_detect_category_priority(t, "")[0] == y)
    tf_correct = sum(1 for t, y in labelled if tfidf_predict(t) == y)
    st.write(f"Keyword detector: **{kw_correct}/{len(labelled)} = {kw_correct/len(labelled)*100:.1f}%**")
    st.write(f"TF-IDF centroid: **{tf_correct}/{len(labelled)} = {tf_correct/len(labelled)*100:.1f}%**")
    test_text = st.text_input("Try a notice title", value="Internal assessment timetable", key="clf_test")
    if test_text:
        st.write(f"Keyword: **{ai_detect_category_priority(test_text, '')}** • TF-IDF: **{tfidf_predict(test_text)}**")

# ---------- Admin login ----------
# ---------- Student accounts ----------

# ---------- Out-of-the-box student features ----------
st.subheader("✨ Out-of-the-Box Campus Features")

if st.session_state.student is not None:
    sid2 = st.session_state.student[0]
    st.write("**🎯 Pick your interests — AI will build your For You feed**")
    interest_options = ["Government Exams", "Internships", "Hackathons", "Competitions", "Inter-college Fest", "Placement", "Exam", "Fees"]
    cursor.execute("SELECT category FROM student_interests WHERE student_id = ?", (sid2,))
    current_interests = [r[0] for r in cursor.fetchall()]
    chosen_interests = st.multiselect("I am interested in", interest_options, default=current_interests)
    if st.button("Save My Interests"):
        cursor.execute("DELETE FROM student_interests WHERE student_id = ?", (sid2,))
        cursor.executemany(
            "INSERT OR IGNORE INTO student_interests (student_id, category) VALUES (?, ?)",
            [(sid2, c) for c in chosen_interests],
        )
        conn.commit()
        award_xp(sid2, 5)
        st.success("Interests saved. Your For You feed is now smarter. +5 XP")
        st.rerun()

    st.write("**🤖 For You — recommended notices**")
    cursor.execute("""
        SELECT title, category, notice_date, priority, department, college
        FROM notices
        WHERE notice_date >= date('now')
        ORDER BY notice_date ASC
        LIMIT 50
    """)
    recs = []
    for r in cursor.fetchall():
        score = 0
        if r[1] in current_interests:
            score += 50
        if r[3] == "Urgent":
            score += 30
        elif r[3] == "Important":
            score += 15
        if r[4] in ("All Departments", st.session_state.student[4]):
            score += 10
        if r[5] in ("All Colleges", st.session_state.student[6]):
            score += 10
        recs.append((score, r))
    for score, r in sorted(recs, reverse=True)[:5]:
        st.write(f"- **{r[0]}** — {r[1]} — {r[2]} — Match score: {score}%")
else:
    st.info("Login to unlock For You recommendations, daily quiz, poll voting and team finder.")

# Daily quiz
st.write("**🧠 Daily 10-Second Quiz (+10 XP)**")
quiz_questions = [
    ("Which keyword creates a function in Python?", ["func", "def", "function", "create"], "def"),
    ("What does AI stand for?", ["Artificial Intelligence", "Auto Internet", "Advanced Input", "Applied Information"], "Artificial Intelligence"),
    ("Which SQL command reads data?", ["INSERT", "SELECT", "DELETE", "DROP"], "SELECT"),
    ("HTML is used for?", ["Styling", "Structure of web page", "Database", "Machine learning"], "Structure of web page"),
    ("Which is a Python library for data?", ["pandas", "photoshop", "excel-only", "chrome"], "pandas"),
    ("GATE exam is mainly for?", ["M.Tech / PSU", "Driving licence", "Sports", "Music"], "M.Tech / PSU"),
    ("GitHub is used for?", ["Code hosting", "Food delivery", "Video editing", "Gaming only"], "Code hosting"),
]
q_text, q_options, q_answer = quiz_questions[today.toordinal() % len(quiz_questions)]
st.write(q_text)
quiz_choice = st.radio("Choose answer", q_options, key="daily_quiz")
if st.session_state.student is not None:
    if st.button("Submit Quiz Answer"):
        cursor.execute(
            "SELECT 1 FROM quiz_attempts WHERE student_id = ? AND quiz_date = ?",
            (st.session_state.student[0], today.isoformat()),
        )
        if cursor.fetchone():
            st.warning("You already attempted today's quiz. Come back tomorrow for a new one.")
        else:
            correct = 1 if quiz_choice == q_answer else 0
            cursor.execute(
                "INSERT OR IGNORE INTO quiz_attempts (student_id, quiz_date, correct) VALUES (?, ?, ?)",
                (st.session_state.student[0], today.isoformat(), correct),
            )
            conn.commit()
            if correct:
                award_xp(st.session_state.student[0], 10)
                st.success("Correct! +10 XP. Brain activated. 🧠")
                st.balloons()
            else:
                st.error(f"Oops. Correct answer: {q_answer}. No XP today, but learning happened.")
            st.rerun()

# Poll of the day
st.write("**🗳️ Campus Poll of the Day**")
st.write("What should college announce more?")
poll_options = ["Internships", "Hackathons", "Government Exams", "Inter-college Fests", "Placement Drives"]
poll_choice = st.radio("Vote", poll_options, key="campus_poll")
if st.session_state.student is not None and st.button("Vote in Poll (+2 XP)"):
    cursor.execute("SELECT 1 FROM poll_votes WHERE student_id = ? AND poll_date = ?", (st.session_state.student[0], today.isoformat()))
    already_voted = cursor.fetchone() is not None
    cursor.execute(
        "INSERT OR REPLACE INTO poll_votes (student_id, poll_date, choice) VALUES (?, ?, ?)",
        (st.session_state.student[0], today.isoformat(), poll_choice),
    )
    conn.commit()
    if already_voted:
        st.info("Vote updated. XP is given only for your first vote today.")
    else:
        award_xp(st.session_state.student[0], 2)
        st.success("Vote counted. +2 XP. Democracy, but make it campus. 🗳️")
    st.rerun()
cursor.execute("SELECT choice, COUNT(*) FROM poll_votes GROUP BY choice")
poll_data = {r[0]: r[1] for r in cursor.fetchall()}
if poll_data:
    st.bar_chart(poll_data)

# Team finder
st.write("**🤝 Hackathon / Competition Team Finder**")
st.write("No team? No problem. Post what you need and find your squad.")
if st.session_state.student is not None:
    with st.form("team_post_form"):
        team_event = st.text_input("Event name", value="National level hackathon")
        team_skill = st.text_input("Skill needed", value="Python / UI design")
        team_message = st.text_area("Message", value="Looking for teammates. Beginners welcome!")
        team_submit = st.form_submit_button("Post Team Request")
        if team_submit:
            cursor.execute(
                "INSERT INTO team_posts (student_name, college, event_title, skill_needed, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (st.session_state.student[1], st.session_state.student[6], team_event, team_skill, team_message, today.isoformat()),
            )
            conn.commit()
            award_xp(st.session_state.student[0], 5)
            st.success("Team request posted. +5 XP")
            st.rerun()
cursor.execute("SELECT student_name, college, event_title, skill_needed, message FROM team_posts ORDER BY id DESC LIMIT 5")
team_rows = cursor.fetchall()
if team_rows:
    for r in team_rows:
        st.write(f"- **{r[0]}** ({r[1]}) needs **{r[3]}** for **{r[2]}** — {r[4]}")
else:
    st.caption("No team requests yet. Be the first squad leader.")

# Deadline calendar
st.write("**🗓️ Next 14 Days Deadline Calendar**")
cursor.execute("""
    SELECT notice_date, title, category
    FROM notices
    WHERE notice_date BETWEEN date('now') AND date('now', '+14 days')
    ORDER BY notice_date ASC
""")
for dte, ttl, cat in cursor.fetchall():
    st.write(f"- **{dte}** — {ttl} ({cat})")



# ---------- Fun zone ----------
st.subheader("🎉 Campus Fun Zone — 2 Minutes, Full Refresh")
st.write("Study, notices, deadlines... and a little campus masti. Come for fun, stay for the opportunity you almost missed.")
fun_col1, fun_col2 = st.columns(2)
with fun_col1:
    st.write("**🎡 Daily Spin Wheel**")
    if st.session_state.student is not None:
        sid_fun = st.session_state.student[0]
        cursor.execute("SELECT reward FROM spin_history WHERE student_id = ? AND spin_date = ?", (sid_fun, today.isoformat()))
        spin_row = cursor.fetchone()
        if spin_row:
            st.success(f"You already spun today and won +{spin_row[0]} XP. Come back tomorrow, luck is loading...")
        elif st.button("🎡 Spin for XP"):
            reward = random.choice([5, 10, 10, 15, 20, 50])
            cursor.execute("INSERT OR IGNORE INTO spin_history (student_id, spin_date, reward) VALUES (?, ?, ?)", (sid_fun, today.isoformat(), reward))
            conn.commit()
            award_xp(sid_fun, reward)
            st.balloons()
            st.success(f"🎉 Jackpot energy! You won +{reward} XP")
            st.rerun()
    else:
        st.caption("Login as student to spin daily and win XP.")
    st.write("**💌 Compliment Generator**")
    compliments = [
        "You are the student group chats depend on. 📱",
        "Your attendance may be low, but your potential is full. 🔥",
        "Future placement cell is already proud of you. 💼",
        "You + consistency = unstoppable combo. 🚀",
        "Today's main character energy is yours. ✨",
    ]
    if st.button("Give me a compliment"):
        st.success(random.choice(compliments))
with fun_col2:
    st.write("**😂 Campus Meme Line of the Day**")
    meme_lines = [
        "Me: I will study from tomorrow. Tomorrow: bro, same. 😭",
        "Attendance 74.9% is not a number, it is a horror movie. 👀",
        "Group project: 1 works, 3 present, 1 disappears. Classic.",
        "Exam tomorrow, notes today, confidence loading...",
        "WiFi slow, motivation slower, deadline fastest. ⏰",
    ]
    st.info(meme_lines[today.toordinal() % len(meme_lines)])
    st.write("**🤔 Would You Rather — Campus Edition**")
    wyr = st.radio("Pick one", ["No 8 AM classes ever", "No assignments ever", "Free canteen food daily", "Exams only MCQ"], key="wyr_radio")
    if st.session_state.student is not None and st.button("Vote Would You Rather (+2 XP)"):
        if not st.session_state.get("wyr_voted_today"):
            award_xp(st.session_state.student[0], 2)
            st.session_state.wyr_voted_today = True
        st.success(f"Voted: {wyr}. +2 XP. Campus democracy wins.")

st.write("**💖 Kindness / Shoutout Wall**")
st.write("Appreciate a friend, thank a teacher, hype your team. Positive campus, strong campus.")
if st.session_state.student is not None:
    with st.form("shoutout_form"):
        shout_msg = st.text_input("Your shoutout", value="Shoutout to my team for finishing the project!")
        shout_submit = st.form_submit_button("Post Shoutout (+3 XP)")
        if shout_submit and shout_msg.strip():
            cursor.execute("INSERT INTO shoutouts (student_name, message, created_at) VALUES (?, ?, ?)", (st.session_state.student[1], shout_msg.strip(), today.isoformat()))
            conn.commit()
            award_xp(st.session_state.student[0], 3)
            st.success("Shoutout posted. +3 XP")
            st.rerun()
cursor.execute("SELECT student_name, message FROM shoutouts ORDER BY id DESC LIMIT 5")
shout_rows = cursor.fetchall()
if shout_rows:
    for name, msg in shout_rows:
        st.write(f"- 💖 **{name}:** {msg}")
else:
    st.caption("No shoutouts yet. Be the first kind human today.")

st.write("**🍅 25-Minute Study Timer Challenge**")
st.write("Pick one subject, phone away, 25 minutes focus. Then 5 minutes break. Small focus, big rank.")
study_subject = st.text_input("I will study", value="M3 Module 1", key="study_subject")
if st.button("Start 25-Min Focus Challenge"):
    st.success(f"Timer started for {study_subject}. Focus mode ON. See you in 25 minutes, topper. 🔥")
    st.progress(0.0, text="25:00 — focus, no group chat, no reels")

# ---------- Real day-to-day student problems ----------
st.subheader("🛠️ Real Student Life — Problems We Actually Face")
st.write("Bus late? WiFi dead? Attendance danger? Lost ID card? Notes missing before exam? This section solves daily campus pain, so students open the app even when there is no notice.")

# Attendance danger calculator
st.write("**📉 Attendance Danger Calculator**")
att_col1, att_col2 = st.columns(2)
classes_attended = att_col1.number_input("Classes attended", min_value=0, value=30, step=1)
classes_total = att_col2.number_input("Total classes held", min_value=1, value=45, step=1)
if classes_total > 0:
    attendance_percent = classes_attended / classes_total * 100
    st.metric("Your Attendance", f"{attendance_percent:.1f}%")
    if attendance_percent >= 85:
        st.success("Safe zone. Faculty cannot scare you today. 😎")
    elif attendance_percent >= 75:
        st.warning("Borderline safe. Do not bunk the next few classes, hero.")
    else:
        needed = 0
        while (classes_attended + needed) / (classes_total + needed) < 0.75 and needed < 200:
            needed += 1
        st.error(f"Danger zone! Attend next {needed} classes continuously to reach 75%. No bunking, attendance is watching you. 👀")

# Mood / wellness check-in
st.write("**💚 10-Second Mood Check-in**")
mood = st.radio("How is student life today?", ["😎 Chill", "🙂 Okay", "😵 Stressed", "😭 Exam panic", "🔥 Motivated"], horizontal=True, key="mood_radio")
if st.session_state.student is not None and st.button("Save Mood Check-in (+2 XP)"):
    cursor.execute(
        "INSERT OR IGNORE INTO mood_checkins (student_id, checkin_date, mood) VALUES (?, ?, ?)",
        (st.session_state.student[0], today.isoformat(), mood),
    )
    conn.commit()
    award_xp(st.session_state.student[0], 2)
    if "Stressed" in mood or "panic" in mood:
        st.info("Take a 1-minute reset: breathe in 4 seconds, hold 4, breathe out 4. Drink water. One small task first. You have got this. 💚")
    else:
        st.success("Mood saved. +2 XP")
    st.rerun()

# Campus help desk
st.write("**🚨 Campus Help Desk — Report Real Problems**")
st.write("WiFi not working, bus issue, hostel/mess problem, lab system dead, classroom projector, water/power — report it. Other students can support it, admin can see what is urgent.")
if st.session_state.student is not None:
    with st.form("issue_form"):
        issue_category = st.selectbox("Problem type", ["WiFi / Internet", "Bus / Transport", "Hostel", "Mess / Canteen", "Classroom", "Lab / Systems", "Library", "Water / Power", "Faculty / Class Change", "Other"])
        issue_title = st.text_input("Problem title", value="WiFi not working in classroom")
        issue_desc = st.text_area("Details", value="Internet is very slow since morning.")
        issue_urgency = st.selectbox("Urgency", ["Normal", "Important", "Urgent"])
        issue_submit = st.form_submit_button("Report Problem (+5 XP)")
        if issue_submit:
            cursor.execute(
                "INSERT INTO campus_issues (student_name, college, category, title, description, urgency, status, created_at) VALUES (?, ?, ?, ?, ?, ?, 'Open', ?)",
                (st.session_state.student[1], st.session_state.student[6], issue_category, issue_title, issue_desc, issue_urgency, today.isoformat()),
            )
            conn.commit()
            award_xp(st.session_state.student[0], 5)
            st.success("Problem reported. +5 XP")
            st.rerun()
cursor.execute("SELECT id, student_name, category, title, urgency, status FROM campus_issues ORDER BY id DESC LIMIT 5")
issue_rows = cursor.fetchall()
if issue_rows:
    for issue_id, sname, cat, ttl, urg, status in issue_rows:
        cursor.execute("SELECT COUNT(*) FROM issue_supports WHERE issue_id = ?", (issue_id,))
        support_count = cursor.fetchone()[0]
        st.write(f"- **[{status}] {ttl}** — {cat} — {urg} — by {sname} — 🙋 {support_count} students face this too")
        if st.session_state.student is not None:
            if st.button(f"Me too 🙋 ({ttl})", key=f"support_{issue_id}"):
                cursor.execute(
                    "INSERT OR IGNORE INTO issue_supports (student_id, issue_id) VALUES (?, ?)",
                    (st.session_state.student[0], issue_id),
                )
                conn.commit()
                st.rerun()
        if st.session_state.is_admin and status != "Resolved":
            if st.button(f"Mark Resolved: {ttl}", key=f"resolve_{issue_id}"):
                cursor.execute("UPDATE campus_issues SET status = 'Resolved' WHERE id = ?", (issue_id,))
                conn.commit()
                st.rerun()
else:
    st.caption("No campus problems reported yet. Peaceful day, rare species.")

# Lost and found
st.write("**🔎 Lost & Found**")
st.write("Lost ID card, bottle, charger, umbrella? Found someone's notebook? Post it here before group chat chaos.")
if st.session_state.student is not None:
    with st.form("lost_found_form"):
        lf_type = st.selectbox("Type", ["Lost", "Found"])
        lf_item = st.text_input("Item name", value="ID card")
        lf_location = st.text_input("Location", value="Near canteen")
        lf_note = st.text_input("Contact note", value="Message me in class group")
        lf_submit = st.form_submit_button("Post Lost / Found (+3 XP)")
        if lf_submit:
            cursor.execute(
                "INSERT INTO lost_found (student_name, item_type, item_name, location, contact_note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (st.session_state.student[1], lf_type, lf_item, lf_location, lf_note, today.isoformat()),
            )
            conn.commit()
            award_xp(st.session_state.student[0], 3)
            st.success("Posted. +3 XP")
            st.rerun()
cursor.execute("SELECT student_name, item_type, item_name, location, contact_note FROM lost_found ORDER BY id DESC LIMIT 5")
for r in cursor.fetchall():
    st.write(f"- **{r[1]}: {r[2]}** at {r[3]} — by {r[0]} — {r[4]}")

# Notes and PYQ sharing
st.write("**📚 Notes, PYQ & Study Material Sharing**")
st.write("Exam tomorrow and notes missing? Students share notes, previous year questions and useful links here.")
if st.session_state.student is not None:
    with st.form("resource_form"):
        res_subject = st.text_input("Subject", value="Mathematics for Computer Science")
        res_type = st.selectbox("Resource type", ["Notes", "Previous Year Questions", "Important Questions", "YouTube / Link", "Lab Record Help"])
        res_title = st.text_input("Title", value="Module 1 easy notes")
        res_link = st.text_input("Link or note", value="Available in class group / library copy")
        res_submit = st.form_submit_button("Share Resource (+5 XP)")
        if res_submit:
            cursor.execute(
                "INSERT INTO resource_posts (student_name, subject, resource_type, title, link_or_note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (st.session_state.student[1], res_subject, res_type, res_title, res_link, today.isoformat()),
            )
            conn.commit()
            award_xp(st.session_state.student[0], 5)
            st.success("Resource shared. +5 XP. You saved someone's exam night.")
            st.rerun()
cursor.execute("SELECT student_name, subject, resource_type, title, link_or_note FROM resource_posts ORDER BY id DESC LIMIT 5")
for r in cursor.fetchall():
    st.write(f"- **{r[3]}** — {r[1]} — {r[2]} — by {r[0]} — {r[4]}")

# Study buddy
st.write("**👥 Study Buddy Finder**")
st.write("Studying alone is boring. Find a buddy for M3, Python, placement aptitude or exam revision.")
if st.session_state.student is not None:
    with st.form("study_buddy_form"):
        buddy_subject = st.text_input("Subject / Goal", value="M3 revision")
        buddy_time = st.text_input("Preferred time", value="Evening 6 PM")
        buddy_goal = st.text_input("Goal", value="Finish Module 1 and 2")
        buddy_submit = st.form_submit_button("Find Study Buddy (+3 XP)")
        if buddy_submit:
            cursor.execute(
                "INSERT INTO study_buddies (student_name, subject, preferred_time, goal, created_at) VALUES (?, ?, ?, ?, ?)",
                (st.session_state.student[1], buddy_subject, buddy_time, buddy_goal, today.isoformat()),
            )
            conn.commit()
            award_xp(st.session_state.student[0], 3)
            st.success("Study buddy post added. +3 XP")
            st.rerun()
cursor.execute("SELECT student_name, subject, preferred_time, goal FROM study_buddies ORDER BY id DESC LIMIT 5")
for r in cursor.fetchall():
    st.write(f"- **{r[0]}** wants to study **{r[1]}** at {r[2]} — Goal: {r[3]}")

st.sidebar.header("Student Account")
if st.session_state.student is None:
    login_tab, register_tab, verify_tab = st.sidebar.tabs(["Student Login", "Register", "Verify / Reset"])

    with login_tab:
        with st.form("student_login_form"):
            login_email = st.text_input("Student email")
            login_password = st.text_input("Student password", type="password")
            login_submitted = st.form_submit_button("Login as Student")
            if login_submitted:
                cursor.execute(
                    "SELECT id, name, usn, email, branch, semester, college, password_hash FROM students WHERE email = ?",
                    (login_email.strip().lower(),),
                )
                row = cursor.fetchone()
                student = row[:7] if row and verify_password(login_password, row[7]) else None
                if student and not (row[7].startswith("$2") or row[7].startswith("pbkdf2$")):
                    cursor.execute("UPDATE students SET password_hash = ? WHERE id = ?", (hash_password(login_password), student[0]))
                    conn.commit()
                if student:
                    st.session_state.student = student
                    st.rerun()
                else:
                    st.error("Wrong email or password. Please register first if you are new.")

    with register_tab:
        with st.form("student_register_form"):
            reg_name = st.text_input("Full name")
            reg_usn = st.text_input("USN")
            reg_email = st.text_input("Email")
            reg_college = st.selectbox(
                "College",
                [college[0] for college in college_list]
            )
            reg_branch = st.selectbox(
                "Branch",
                [dept[0] for dept in college_departments]
            )
            reg_semester = st.selectbox("Semester", ["1", "2", "3", "4", "5", "6", "7", "8"])
            reg_password = st.text_input("Create password", type="password")
            register_submitted = st.form_submit_button("Create Student Account")
            if register_submitted:
                if not reg_name.strip() or not reg_usn.strip() or not reg_email.strip() or not reg_password:
                    st.error("Please fill all fields.")
                else:
                    try:
                        cursor.execute(
                            """
                            INSERT INTO students (name, usn, email, branch, semester, password_hash, college)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                reg_name.strip(),
                                reg_usn.strip().upper(),
                                reg_email.strip().lower(),
                                reg_branch,
                                reg_semester,
                                hash_password(reg_password),
                                reg_college,
                            ),
                        )
                        token = py_secrets.token_urlsafe(24)
                        cursor.execute("UPDATE students SET verify_token = ? WHERE email = ?", (token, reg_email.strip().lower()))
                        conn.commit()
                        send_email_alert([reg_email.strip().lower()], "Verify your Smart Notice account", f"Welcome {reg_name.strip()}!\n\nYour verification code is:\n{token}\n\nOpen the app, go to Student Account > Verify / Reset, and paste this code.")
                        st.success("Account created. Check your email for a verification code, then verify and login.")
                    except Exception:
                        st.error("This USN or email is already registered. Please login.")
    with verify_tab:
        st.write("**Verify email**")
        v_email = st.text_input("Your email", key="verify_email")
        v_code = st.text_input("Verification code from email", key="verify_code")
        if st.button("Verify My Email"):
            cursor.execute("UPDATE students SET email_verified = 1, verify_token = NULL WHERE email = ? AND verify_token = ?", (v_email.strip().lower(), v_code.strip()))
            conn.commit()
            st.success("Email verified." if cursor.rowcount else "Code did not match. Check your email.")
        st.divider()
        st.write("**Forgot password?**")
        r_email = st.text_input("Registered email", key="reset_email")
        if st.button("Email Me a Reset Code"):
            token = py_secrets.token_urlsafe(24)
            cursor.execute("UPDATE students SET reset_token = ? WHERE email = ?", (token, r_email.strip().lower()))
            conn.commit()
            if cursor.rowcount:
                send_email_alert([r_email.strip().lower()], "Smart Notice password reset code", f"Your password reset code is:\n{token}\n\nIf you did not request this, ignore this email.")
            st.info("If that email is registered, a reset code has been sent.")
        reset_code = st.text_input("Reset code", key="reset_code")
        new_password = st.text_input("New password", type="password", key="new_password")
        if st.button("Set New Password"):
            if len(new_password) < 8:
                st.error("Use at least 8 characters.")
            else:
                cursor.execute("UPDATE students SET password_hash = ?, reset_token = NULL WHERE email = ? AND reset_token = ?", (hash_password(new_password), r_email.strip().lower(), reset_code.strip()))
                conn.commit()
                st.success("Password updated. Login now." if cursor.rowcount else "Reset code did not match.")

else:
    student_id, student_name, student_usn, student_email, student_branch, student_semester, student_college = st.session_state.student
    st.sidebar.success(f"Welcome, {student_name}")
    st.sidebar.write(f"USN: {student_usn}")
    st.sidebar.write(f"{student_branch} - Semester {student_semester}")
    st.sidebar.write(student_college)
    cursor.execute("SELECT COALESCE(email_alerts, 1) FROM students WHERE id = ?", (student_id,))
    alerts_on = cursor.fetchone()[0] == 1
    new_alerts = st.sidebar.toggle("📧 Email alerts for new notices", value=alerts_on)
    if new_alerts != alerts_on:
        cursor.execute("UPDATE students SET email_alerts = ? WHERE id = ?", (1 if new_alerts else 0, student_id))
        conn.commit()
        st.sidebar.success("Email alert preference saved.")
        st.rerun()
    if st.sidebar.button("Student Logout"):
        st.session_state.student = None
        st.rerun()

st.sidebar.divider()
st.sidebar.header("Admin Login")
if not st.session_state.is_admin:
    import time as _time
    _locked_until = st.session_state.get("admin_locked_until", 0)
    if _time.time() < _locked_until:
        st.sidebar.error("Too many wrong tries. Admin login locked for 5 minutes.")
    password = st.sidebar.text_input("Admin password", type="password")
    if st.sidebar.button("Login as Admin"):
        if _time.time() < _locked_until:
            st.sidebar.error("Locked. Try again after 5 minutes.")
        elif ADMIN_PASSWORD and len(ADMIN_PASSWORD) >= 12 and py_secrets.compare_digest(password, ADMIN_PASSWORD):
            st.session_state.is_admin = True
            st.session_state.admin_failed = 0
            st.rerun()
        else:
            st.session_state.admin_failed = st.session_state.get("admin_failed", 0) + 1
            if st.session_state.admin_failed >= 5:
                st.session_state.admin_locked_until = _time.time() + 300
                st.session_state.admin_failed = 0
            st.sidebar.error("Wrong password.")
    st.sidebar.info("Students can view, search and filter notices. Only admin can add or delete notices.")
    if not ADMIN_PASSWORD:
        st.sidebar.warning("Admin login is disabled until ADMIN_PASSWORD is set in Streamlit secrets.")
else:
    st.sidebar.success("Logged in as Admin")
    if st.sidebar.button("Logout"):
        st.session_state.is_admin = False
        st.rerun()

    st.sidebar.header("📧 Email Alerts")
    test_email = st.sidebar.text_input("Send test email to", value="")
    if st.sidebar.button("Send Test Email Alert"):
        sent, message = send_email_alert([test_email.strip()], "Main Character Campus - Test Email", "Hello! Email alerts are working for Main Character Campus.\n\nOpen the app: https://smart-notice-amrutha.streamlit.app")
        if sent:
            st.sidebar.success(message)
        else:
            st.sidebar.warning(message)
    if st.sidebar.button("📧 Send Daily Digest Email"):
        cursor.execute("SELECT email FROM students WHERE COALESCE(email_alerts, 1) = 1")
        digest_recipients = [r[0] for r in cursor.fetchall()]
        cursor.execute("""
            SELECT title, category, notice_date, priority FROM notices
            WHERE notice_date BETWEEN date('now') AND date('now', '+7 days')
            ORDER BY notice_date ASC LIMIT 10
        """)
        lines = [f"- {r[2]} | {r[1]} | {r[0]} | {r[3]}" for r in cursor.fetchall()]
        body = "Good morning student!\n\nYour daily campus update from Main Character Campus:\n\n" + ("\n".join(lines) if lines else "No deadlines in the next 7 days.") + "\n\nProtect your streak: open the app, check in, read one notice.\nhttps://smart-notice-amrutha.streamlit.app"
        sent, message = send_email_alert(digest_recipients, "📰 Daily Campus Update + Streak Reminder", body)
        if sent:
            st.sidebar.success(message)
        else:
            st.sidebar.warning(message)
    st.sidebar.header("Add New Notice")
    with st.sidebar.form("add_notice_form"):
        title = st.text_input("Notice title")
        category = st.selectbox(
            "Category",
            ["AI Auto Detect", "Exam", "Fees", "Placement", "Government Exams", "Internships", "Hackathons", "Competitions", "Inter-college Fest", "Holiday", "General"]
        )
        notice_date = st.date_input("Notice date", value=ist_today())
        description = st.text_area("Description")
        priority = st.selectbox("Priority", ["AI Auto Detect", "Urgent", "Important", "Normal"])
        department = st.selectbox(
            "Target department",
            ["All Departments"] + [dept[0] for dept in college_departments]
        )
        college = st.selectbox(
            "Target college",
            ["All Colleges"] + [college_item[0] for college_item in college_list]
        )
        attachment = st.file_uploader("Attach PDF or image (optional)", type=["pdf", "png", "jpg", "jpeg"])
        submitted = st.form_submit_button("Publish Notice")

        if submitted:
            if title.strip() == "":
                st.sidebar.error("Please enter a notice title.")
            else:
                ai_category, ai_priority = ai_detect_category_priority(title, description)
                if category == "AI Auto Detect":
                    category = ai_category
                if priority == "AI Auto Detect":
                    priority = ai_priority
                cursor.execute(
                    """
                    INSERT INTO notices
                    (title, category, notice_date, description, priority, department, college, attachment_name, attachment_data, attachment_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        title.strip(),
                        category,
                        notice_date.isoformat(),
                        description.strip(),
                        priority,
                        department,
                        college,
                        attachment.name if attachment else None,
                        attachment.getvalue() if attachment else None,
                        attachment.type if attachment else None,
                    ),
                )
                conn.commit()
                # Email alert to matching real students
                cursor.execute(
                    """
                    SELECT email FROM students
                    WHERE COALESCE(email_alerts, 1) = 1
                      AND (? = 'All Colleges' OR college = ? OR college IS NULL)
                      AND (? = 'All Departments' OR branch = ?)
                    """,
                    (college, college, department, department),
                )
                recipients = [row[0] for row in cursor.fetchall()]
                sent, email_message = send_email_alert(
                    recipients,
                    f"[{priority}] {category}: {title.strip()}",
                    f"Hello student,\n\nA new notice was published on Main Character Campus.\n\nTitle: {title.strip()}\nCategory: {category}\nPriority: {priority}\nDate: {notice_date.isoformat()}\nCollege: {college}\nDepartment: {department}\n\n{description.strip()}\n\nOpen the app: https://smart-notice-amrutha.streamlit.app\n\nNotices, grades, skills, resume, comeback — be the main character of your campus life.",
                )
                st.session_state.email_status = email_message
                send_push_alert("🚨 "+title.strip(), description.strip()[:160])
                st.sidebar.success("Notice published successfully! Push sent.")
                st.sidebar.info(email_message)
                st.rerun()

# ---------- Notice list ----------

# ---------- Students database (admin only) ----------
if st.session_state.is_admin:
    st.subheader("Students Database")
    student_search = st.text_input("Search students by name, USN, college, branch or semester")
    cursor.execute(
        """
        SELECT name, usn, email, college, branch, semester
        FROM students
        WHERE name LIKE ? OR usn LIKE ? OR college LIKE ? OR branch LIKE ? OR semester LIKE ?
        ORDER BY college, branch, semester, name
        """,
        (f"%{student_search}%", f"%{student_search}%", f"%{student_search}%", f"%{student_search}%", f"%{student_search}%"),
    )
    student_rows = cursor.fetchall()
    st.write(f"Showing {len(student_rows)} students")
    st.dataframe(
        [
            {
                "Name": row[0],
                "USN": row[1],
                "Email": row[2],
                "College": row[3],
                "Branch": row[4],
                "Semester": row[5],
            }
            for row in student_rows
        ],
        width="stretch",
    )


    st.subheader("✏️ Edit a Notice")
    cursor.execute("SELECT id, title FROM notices ORDER BY notice_date DESC, id DESC")
    edit_options = cursor.fetchall()
    if edit_options:
        edit_id = st.selectbox("Choose notice to edit", [r[0] for r in edit_options], format_func=lambda x: dict(edit_options)[x])
        cursor.execute("SELECT title, category, notice_date, description, priority FROM notices WHERE id = ?", (edit_id,))
        e_title, e_cat, e_date, e_desc, e_pri = cursor.fetchone()
        with st.form("edit_notice_form"):
            new_title = st.text_input("Title", value=e_title)
            new_desc = st.text_area("Description", value=e_desc or "")
            new_priority = st.selectbox("Priority", ["Urgent", "Important", "Normal"], index=["Urgent", "Important", "Normal"].index(e_pri) if e_pri in ["Urgent", "Important", "Normal"] else 2)
            if st.form_submit_button("Save Notice Changes"):
                cursor.execute("UPDATE notices SET title = ?, description = ?, priority = ? WHERE id = ?", (new_title.strip(), new_desc.strip(), new_priority, edit_id))
                conn.commit()
                st.success("Notice updated.")
                st.rerun()
    st.subheader("🚨 Urgent Notices — Who Has Not Read?")
    cursor.execute("""
        SELECT n.title, s.name, s.usn, s.email, s.college, s.branch
        FROM notices n CROSS JOIN students s
        LEFT JOIN notice_reads r ON r.notice_id = n.id AND r.student_id = s.id
        WHERE n.priority = 'Urgent' AND r.student_id IS NULL
        ORDER BY n.notice_date, s.name
    """)
    unread_rows = cursor.fetchall()
    st.write(f"{len(unread_rows)} unread urgent-notice records")
    if unread_rows:
        st.dataframe([{"Notice": r[0], "Student": r[1], "USN": r[2], "Email": r[3], "College": r[4], "Branch": r[5]} for r in unread_rows], width="stretch")
        out = io.StringIO(); w = csv.writer(out)
        w.writerow(["Notice", "Student", "USN", "Email", "College", "Branch"]); w.writerows(unread_rows)
        st.download_button("Download unread urgent report CSV", out.getvalue(), "unread_urgent_report.csv", "text/csv")

st.subheader("Latest Notices")

search = st.text_input("Search notices")
st.write("**Categories**")
selected_category = st.radio(
    "Filter by category",
    ["All", "Exam", "Fees", "Placement", "Government Exams", "Internships", "Hackathons", "Competitions", "Inter-college Fest", "Holiday", "General"],
    horizontal=True,
)
show_saved_only = False
if st.session_state.student is not None:
    show_saved_only = st.checkbox("Show my saved notices only")

query = """
SELECT id, title, category, notice_date, description, priority, department, college
FROM notices
WHERE (title LIKE ? OR description LIKE ?)
"""
params = [f"%{search}%", f"%{search}%"]

if selected_category != "All":
    query += " AND category = ?"
    params.append(selected_category)

if st.session_state.student is not None:
    query += " AND (department = 'All Departments' OR department = ? OR department IS NULL)"
    params.append(st.session_state.student[4])
    query += " AND (college = 'All Colleges' OR college = ? OR college IS NULL)"
    params.append(st.session_state.student[6])

if show_saved_only and st.session_state.student is not None:
    query += " AND id IN (SELECT notice_id FROM saved_notices WHERE student_id = ?)"
    params.append(st.session_state.student[0])

query += " ORDER BY notice_date ASC, id DESC"

cursor.execute(query, params)
notices = cursor.fetchall()

# Download notices as CSV
output = io.StringIO()
writer = csv.writer(output)
writer.writerow(["Title", "Category", "Date", "Description", "Priority", "Department", "College"])
for notice_id, title, category, notice_date, description, priority, department, college in notices:
    writer.writerow([title, category, notice_date, description, priority, department, college])

st.download_button(
    label="Download notices as CSV",
    data=output.getvalue(),
    file_name="college_notices.csv",
    mime="text/csv",
)

category_icons = {
    "Exam": "📝",
    "Fees": "💰",
    "Placement": "💼",
    "Government Exams": "🏛️",
    "Internships": "🧑‍💻",
    "Hackathons": "💻",
    "Competitions": "🏆",
    "Inter-college Fest": "🎪",
    "Holiday": "🎉",
    "General": "📌",
}

if not notices:
    st.info("No notices found.")
else:
    for notice_id, title, category, notice_date, description, priority, department, college in notices:
        try:
            d = datetime.strptime(notice_date, "%Y-%m-%d").date()
            days_left = (d - today).days
            if days_left < 0:
                deadline_text = "Expired"
            elif days_left == 0:
                deadline_text = "Today"
            elif days_left == 1:
                deadline_text = "Tomorrow"
            else:
                deadline_text = f"{days_left} days left"
        except ValueError:
            deadline_text = ""

        icon = category_icons.get(category, "📌")
        message = f"**{icon} {category.upper()}: {title}**\n\nCollege: {college or 'All Colleges'}\n\nDepartment: {department or 'All Departments'}\n\nDate: {notice_date} ({deadline_text})"
        if description:
            message += f"\n\n{description}"

        if priority == "Urgent":
            st.error(message)
        elif priority == "Important":
            st.warning(message)
        else:
            st.info(message)

        cursor.execute("SELECT COUNT(*) FROM notice_reads WHERE notice_id = ?", (notice_id,))
        read_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM notice_interests WHERE notice_id = ?", (notice_id,))
        interested_count = cursor.fetchone()[0]
        st.caption(f"👀 {read_count} students read this • 🙋 {interested_count} students are interested")
        cursor.execute("SELECT attachment_name, attachment_data, attachment_type FROM notices WHERE id = ?", (notice_id,))
        att = cursor.fetchone()
        if att and att[0] and att[1]:
            st.download_button(f"📎 Download {att[0]}", att[1], att[0], att[2] or "application/octet-stream", key=f"att_{notice_id}")

        if st.session_state.student is not None:
            cursor.execute(
                "SELECT 1 FROM notice_reads WHERE student_id = ? AND notice_id = ?",
                (st.session_state.student[0], notice_id),
            )
            if cursor.fetchone() is None:
                if st.button(f"✅ Got it, I read this (+5 XP): {title}", key=f"read_{notice_id}"):
                    cursor.execute(
                        "INSERT OR IGNORE INTO notice_reads (student_id, notice_id, read_at) VALUES (?, ?, ?)",
                        (st.session_state.student[0], notice_id, today.isoformat()),
                    )
                    conn.commit()
                    award_xp(st.session_state.student[0], 5)
                    st.rerun()
            else:
                st.caption("✅ You already read this. Smart student behaviour.")

            cursor.execute(
                "SELECT 1 FROM notice_interests WHERE student_id = ? AND notice_id = ?",
                (st.session_state.student[0], notice_id),
            )
            if cursor.fetchone() is None:
                if st.button(f"🙋 I'm Interested / Register Interest (+5 XP): {title}", key=f"interest_{notice_id}"):
                    cursor.execute(
                        "INSERT OR IGNORE INTO notice_interests (student_id, notice_id) VALUES (?, ?)",
                        (st.session_state.student[0], notice_id),
                    )
                    conn.commit()
                    award_xp(st.session_state.student[0], 5)
                    st.rerun()
            else:
                st.caption("🙋 You registered interest for this.")

            cursor.execute(
                "SELECT 1 FROM saved_notices WHERE student_id = ? AND notice_id = ?",
                (st.session_state.student[0], notice_id),
            )
            already_saved = cursor.fetchone() is not None
            if already_saved:
                if st.button(f"Remove saved: {title}", key=f"unsave_{notice_id}"):
                    cursor.execute(
                        "DELETE FROM saved_notices WHERE student_id = ? AND notice_id = ?",
                        (st.session_state.student[0], notice_id),
                    )
                    conn.commit()
                    st.rerun()
            else:
                if st.button(f"Save notice (+3 XP): {title}", key=f"save_{notice_id}"):
                    cursor.execute(
                        "INSERT OR IGNORE INTO saved_notices (student_id, notice_id) VALUES (?, ?)",
                        (st.session_state.student[0], notice_id),
                    )
                    conn.commit()
                    award_xp(st.session_state.student[0], 3)
                    st.rerun()

        if st.session_state.is_admin:
            if st.button(f"Delete: {title}", key=f"delete_{notice_id}"):
                cursor.execute("DELETE FROM notices WHERE id = ?", (notice_id,))
                conn.commit()
                st.success("Notice deleted.")
                st.rerun()
