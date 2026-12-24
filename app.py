
import os
import sys
import sqlite3
import hashlib
import hmac
import secrets
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
load_dotenv(os.path.join(BASE_DIR, ".env"))

from src.pdf_processor import extract_text_from_pdf
from src.text_chunker import create_chunks
from src.embeddings import create_vector_store, search_chunks
from src.rag_pipeline import generate_answer
from src.document_analyzer import analyze_document
from src.document_intelligence import classify_document, compare_documents
from src.advanced_extraction import (
    extract_information,
    export_extraction_to_excel,
)

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# CUSTOM CSS
# =========================================================


st.markdown("""
<style>
/* ===== MAIN APP BACKGROUND ===== */
.stApp {
    background: linear-gradient(135deg, #eef2ff 0%, #fdf2f8 50%, #eff6ff 100%);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #312e81 55%, #4c1d95 100%);
}

[data-testid="stSidebar"] * {
    color: #ffffff;
}

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.18);
    border-left: 5px solid #a78bfa;
    border-radius: 12px;
    padding: 12px 10px;
    margin: 5px 0;
    transition: all 0.25s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(255,255,255,0.23);
    transform: translateX(5px);
    box-shadow: 0 5px 18px rgba(0,0,0,0.2);
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(1) { border-left-color: #facc15; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(2) { border-left-color: #38bdf8; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(3) { border-left-color: #4ade80; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(4) { border-left-color: #c084fc; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(5) { border-left-color: #fb923c; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(6) { border-left-color: #f472b6; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(7) { border-left-color: #2dd4bf; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(8) { border-left-color: #f87171; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(9) { border-left-color: #a3e635; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(10) { border-left-color: #60a5fa; }
[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(11) { border-left-color: #e879f9; }

/* ===== HEADINGS ===== */
h1 {
    color: #312e81 !important;
    font-weight: 850 !important;
}

h2 {
    color: #4338ca !important;
    font-weight: 750 !important;
}

h3 {
    color: #6d28d9 !important;
    font-weight: 700 !important;
}

/* ===== METRIC CARDS ===== */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #ffffff, #eef2ff);
    border: 1px solid #c7d2fe;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(79,70,229,0.10);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 25px rgba(79,70,229,0.18);
}

[data-testid="stMetricLabel"] {
    color: #4338ca !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 850 !important;
}

/* ===== BUTTONS ===== */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(100deg, #4f46e5, #9333ea, #db2777);
    color: white !important;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1.2rem;
    font-weight: 700;
    transition: all 0.25s ease;
    box-shadow: 0 4px 12px rgba(79,70,229,0.2);
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(147,51,234,0.3);
}

/* ===== INPUTS ===== */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
    border-color: #c4b5fd;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #7c3aed;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.15);
}

/* ===== TABS ===== */
.stTabs [data-baseweb="tab"] {
    color: #4f46e5;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #9333ea !important;
    border-bottom-color: #9333ea !important;
}

/* ===== CONTENT PANELS ===== */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.88);
    border: 1px solid #ddd6fe;
    border-radius: 16px;
    box-shadow: 0 5px 16px rgba(79,70,229,0.07);
}

/* ===== ALERTS ===== */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* ===== FILE UPLOADER ===== */
[data-testid="stFileUploader"] {
    background: #f5f3ff;
    border: 2px dashed #a78bfa;
    border-radius: 16px;
    padding: 12px;
}

/* ===== DATA TABLES ===== */
[data-testid="stDataFrame"] {
    border: 1px solid #c4b5fd;
    border-radius: 12px;
    overflow: hidden;
}

/* ===== FOOTER ===== */
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE
# =========================================================

AUTH_DB = os.path.join(BASE_DIR, "documind_users.db")


def db_connection():
    return sqlite3.connect(AUTH_DB, check_same_thread=False)


def init_database():
    with db_connection() as con:
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_comparison_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                documents TEXT NOT NULL,
                report TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        con.commit()


def hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        310000
    )

    return digest.hex(), salt.hex()


def register_user(username, email, password):
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    try:
        with db_connection() as con:
            con.execute(
                """
                INSERT INTO users
                (username,email,password_hash,salt,created_at)
                VALUES(?,?,?,?,?)
                """,
                (
                    username,
                    email,
                    password_hash,
                    salt,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            con.commit()

        return True, "Account created. You can now log in."

    except sqlite3.IntegrityError:
        return False, "That username or email is already registered."


def authenticate_user(identifier, password):
    with db_connection() as con:
        row = con.execute(
            """
            SELECT id, username, email, password_hash, salt
            FROM users
            WHERE username=? OR email=?
            """,
            (identifier.strip(), identifier.strip().lower()),
        ).fetchone()

    if not row:
        return None

    calculated, _ = hash_password(password, row[4])

    if hmac.compare_digest(calculated, row[3]):
        return {
            "id": row[0],
            "username": row[1],
            "email": row[2],
        }

    return None


def save_user_report(user_id, documents, report):
    with db_connection() as con:
        con.execute(
            """
            INSERT INTO user_comparison_history
            (user_id,documents,report,created_at)
            VALUES(?,?,?,?)
            """,
            (
                user_id,
                " | ".join(documents),
                report,
                datetime.now().strftime("%d-%m-%Y %I:%M %p"),
            ),
        )
        con.commit()


def load_user_reports(user_id):
    with db_connection() as con:
        return con.execute(
            """
            SELECT id,documents,report,created_at
            FROM user_comparison_history
            WHERE user_id=?
            ORDER BY id DESC
            """,
            (user_id,),
        ).fetchall()


init_database()


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "user": None,
    "documents": {},
    "chunks": [],
    "index": None,
    "chat_history": [],
    "processed": False,
    "last_processed": None,
    "full_analysis_results": {},
    "classification_result": None,
    "classification_name": None,
    "comparison_result": None,
   "ats_analysis_result": None,
"ats_analysis_name": None,
"ats_analysis_jd": None,
"ats_analysis_file_hash": None,
"multi_document_report": None,

    # Sequential Q&A state
    "seq_current": 0,
    "seq_answers": {},
    "seq_sources": {},
    "seq_completed": False,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# LOGIN / REGISTRATION
# =========================================================

if not st.session_state.user:

    st.markdown("""
    <div class="hero">
      <h1>📚 DocuMind AI</h1>
      <p>Your intelligent multi-document research assistant</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, register_tab = st.tabs([
        "🔐 Login",
        "✨ Create Account"
    ])

    with login_tab:
        st.subheader("Welcome back")

        with st.form("login_form"):
            identifier = st.text_input("Username or email")
            login_password = st.text_input("Password", type="password")

            login_submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_submit:
            user = authenticate_user(identifier, login_password)

            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Incorrect username/email or password.")

    with register_tab:
        st.subheader("Create your DocuMind account")

        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_email = st.text_input("Email address")
            new_password = st.text_input(
                "Create password (minimum 8 characters)",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            register_submit = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_submit:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                ok, message = register_user(
                    new_username,
                    new_email,
                    new_password
                )
                (st.success if ok else st.error)(message)

    st.info("Create an account first, then log in to access your private workspace.")
    st.stop()


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

user = st.session_state.user

st.sidebar.markdown("## 📚 DocuMind AI")
st.sidebar.caption("Intelligent Document Research Assistant")
st.sidebar.divider()
st.sidebar.success(f"Welcome, {user['username']}!")

pages = [
    "🏠 Dashboard",
    "📄 Documents",
    "💬 AI Assistant",
    "🧠 Document Intelligence",
    "📑 Full Document Analysis",
    "🔍 Information Extraction",
    "📊 Resume ATS Analyzer",
    "📚 Multi-Document Comparison",
    "🕘 Saved Report History",
    "💬 Chat History",
    "ℹ️ About Project",
]

page = st.sidebar.radio(
    "NAVIGATION",
    pages,
    label_visibility="collapsed"
)

if st.sidebar.button("🚪 Logout", use_container_width=True):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Powered by AI • DocuMind AI")


# =========================================================
# COMMON HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>📚 DocuMind AI</h1>
    <p>Your intelligent multi-document research assistant.</p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# DASHBOARD
# =========================================================

if page == "🏠 Dashboard":

    st.subheader("📊 Dashboard Overview")

    total_docs = len(st.session_state.documents)
    total_chunks = len(st.session_state.chunks)
    total_questions = len(st.session_state.chat_history)

    c1, c2, c3 = st.columns(3)

    c1.metric("📄 Documents Uploaded", total_docs)
    c2.metric("🧩 Text Chunks", total_chunks)
    c3.metric("💬 Questions Asked", total_questions)

    st.divider()
    st.subheader("🚀 Explore DocuMind AI")

    col1, col2 = st.columns(2)

    with col1:
        st.info("""
        **📄 Document Management**

        Upload multiple PDF files and manage your documents.
        """)

        st.success("""
        **💬 AI Assistant**

        Ask questions one at a time and receive document-grounded answers.
        """)

        st.warning("""
        **🧠 Document Intelligence**

        Automatically classify and compare documents.
        """)

    with col2:
        st.info("""
        **📑 Full Document Analysis**

        Generate detailed AI summaries of complete documents.
        """)

        st.success("""
        **🔍 Information Extraction**

        Extract structured information from uploaded PDFs.
        """)

        st.warning("""
        **📊 Resume ATS Analyzer**

        Compare your resume with a job description.
        """)

    st.divider()
    st.subheader("📌 Workspace Status")

    if total_docs == 0:
        st.warning("No documents uploaded yet. Go to Documents to get started.")
    else:
        st.success(f"{total_docs} document(s) are ready for analysis.")

        for name in st.session_state.documents:
            st.write(f"📄 {name}")


# =========================================================
# DOCUMENT UPLOAD AND MANAGEMENT
# =========================================================

elif page == "📄 Documents":

    st.subheader("📄 Document Management")
    st.write("Upload your PDF documents to begin your research.")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader"
    )

    if st.button("⚙️ Process Documents", use_container_width=True):

        if not uploaded_files:
            st.warning("Please upload at least one PDF.")

        else:
            new_documents = {}
            all_chunks = []

            progress = st.progress(0)
            status = st.empty()

            for i, uploaded_file in enumerate(uploaded_files):

                try:
                    status.info(f"Processing {uploaded_file.name}...")

                    pages, extraction_status = extract_text_from_pdf(
                        uploaded_file
                    )

                    if not pages:
                        st.warning(
                            f"No readable text found in {uploaded_file.name}."
                        )
                        continue

                    chunks = create_chunks(pages)

                    if not chunks:
                        st.warning(
                            f"No text chunks created for {uploaded_file.name}."
                        )
                        continue

                    new_documents[uploaded_file.name] = {
                        "pages": pages,
                        "chunks": chunks,
                        "status": extraction_status,
                    }

                    all_chunks.extend(chunks)
                    progress.progress((i + 1) / len(uploaded_files))

                except Exception as e:
                    st.error(f"Error processing {uploaded_file.name}: {e}")

            if all_chunks:

                try:
                    status.info("Creating document search index...")

                    index, indexed_chunks = create_vector_store(all_chunks)

                    st.session_state.documents = new_documents
                    st.session_state.chunks = indexed_chunks
                    st.session_state.index = index
                    st.session_state.processed = True
                    st.session_state.last_processed = datetime.now()

                    # Reset sequential Q&A after new document processing
                    st.session_state.seq_current = 0
                    st.session_state.seq_answers = {}
                    st.session_state.seq_sources = {}
                    st.session_state.seq_completed = False

                    status.success("Documents processed successfully!")

                    st.success(
                        f"Successfully processed {len(new_documents)} PDF document(s)."
                    )

                    st.balloons()

                except Exception as e:
                    status.empty()
                    st.error(f"Index creation failed: {e}")

            else:
                status.empty()
                st.error("No documents could be processed.")

    st.divider()
    st.subheader("📚 Uploaded Documents")

    if st.session_state.documents:

        for name, data in list(st.session_state.documents.items()):

            with st.expander(f"📄 {name}"):

                st.write(f"**Pages:** {len(data['pages'])}")
                st.write(f"**Text chunks:** {len(data['chunks'])}")
                st.write(f"**Status:** {data['status']}")

                if st.button(f"🗑️ Remove {name}", key=f"remove_{name}"):

                    del st.session_state.documents[name]

                    remaining_chunks = []

                    for document in st.session_state.documents.values():
                        remaining_chunks.extend(document["chunks"])

                    st.session_state.chunks = remaining_chunks

                    if remaining_chunks:
                        try:
                            index, indexed_chunks = create_vector_store(
                                remaining_chunks
                            )
                            st.session_state.index = index
                            st.session_state.chunks = indexed_chunks
                            st.session_state.processed = True
                        except Exception as e:
                            st.error(f"Could not rebuild search index: {e}")
                            st.session_state.index = None
                            st.session_state.processed = False
                    else:
                        st.session_state.index = None
                        st.session_state.processed = False

                    st.session_state.seq_current = 0
                    st.session_state.seq_answers = {}
                    st.session_state.seq_sources = {}
                    st.session_state.seq_completed = False

                    st.rerun()

    else:
        st.info("Your uploaded documents will appear here.")
# 
# =========================================================
# AI ASSISTANT - SEQUENTIAL Q&A + ASK YOUR OWN QUESTION
# =========================================================

elif page == "💬 AI Assistant":

    st.subheader("💬 AI Document Assistant")

    st.write(
        "Answer predefined questions one at a time, "
        "or ask your own questions about uploaded PDFs."
    )

    if not st.session_state.processed:
        st.warning("Please upload and process PDF documents first.")

    else:

        SEQUENTIAL_QUESTIONS = [
            "What are my education qualifications, institutions and CGPAs?",
            "What technical skills are mentioned in my resume?",
            "List all my projects and their technologies.",
            "What certifications and internships are mentioned?",
            "What is my expected B.Tech graduation year?",
            "Summarize the important information in the VJH 2026 Problem Statements PDF.",
            "Which technologies from my resume match the VJH problem statements?",
            "Identify any missing or unclear information."
        ]

        TOTAL_QUESTIONS = len(SEQUENTIAL_QUESTIONS)

        # Initialize additional question history
        if "custom_qa_history" not in st.session_state:
            st.session_state.custom_qa_history = []

        # =================================================
        # SECTION 1: SEQUENTIAL QUESTIONS
        # =================================================

        st.markdown("## 📋 Predefined Questions")

        if st.button("🔄 Start New Q&A Session"):

            st.session_state.seq_current = 0
            st.session_state.seq_answers = {}
            st.session_state.seq_sources = {}
            st.session_state.seq_completed = False

            st.rerun()

        st.divider()

        current = st.session_state.seq_current
        completed_count = len(st.session_state.seq_answers)

        st.markdown(
            f"### Question {current + 1} of {TOTAL_QUESTIONS}"
        )

        st.progress(completed_count / TOTAL_QUESTIONS)

        st.caption(
            f"{completed_count} of {TOTAL_QUESTIONS} questions completed"
        )

        current_question = SEQUENTIAL_QUESTIONS[current]

        st.markdown("### ❓ Your Question")
        st.info(current_question)

        # GENERATE SEQUENTIAL ANSWER
        if current not in st.session_state.seq_answers:

            if st.button(
                "🤖 Generate Answer",
                use_container_width=True,
                key=f"generate_sequential_{current}"
            ):

                try:
                    with st.spinner(
                        "Searching uploaded PDFs and generating answer..."
                    ):

                        results = search_chunks(
                            current_question,
                            st.session_state.index,
                            st.session_state.chunks,
                            top_k=10
                        )

                        answer = generate_answer(
                            current_question,
                            results
                        )

                    st.session_state.seq_answers[current] = {
                        "question": current_question,
                        "answer": answer
                    }

                    unique_sources = []
                    seen_sources = set()

                    for result in results:

                        if isinstance(result, dict):

                            document = result.get(
                                "document",
                                "Unknown document"
                            )

                            page_number = result.get("page", "N/A")

                            source_key = (
                                document,
                                str(page_number)
                            )

                            if source_key not in seen_sources:

                                seen_sources.add(source_key)

                                unique_sources.append({
                                    "document": document,
                                    "page": page_number
                                })

                    st.session_state.seq_sources[current] = unique_sources

                    st.session_state.chat_history.append({
                        "question": current_question,
                        "answer": answer,
                        "time": datetime.now().strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    })

                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to generate answer: {e}")

        # DISPLAY SEQUENTIAL ANSWER
        if current in st.session_state.seq_answers:

            saved_answer = st.session_state.seq_answers[current]

            st.divider()
            st.markdown("### 🧠 AI Answer")
            st.markdown(saved_answer["answer"])

            st.markdown("### 📚 Source Documents")

            sources = st.session_state.seq_sources.get(current, [])

            if sources:

                for source in sources:
                    st.info(
                        f"📄 {source['document']} | "
                        f"Page {source['page']}"
                    )

            else:
                st.caption("No source references were returned.")

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                if current > 0:

                    if st.button(
                        "⬅️ Previous Question",
                        use_container_width=True
                    ):
                        st.session_state.seq_current -= 1
                        st.rerun()

            with col2:

                if current < TOTAL_QUESTIONS - 1:

                    if st.button(
                        "➡️ Next Question",
                        use_container_width=True
                    ):
                        st.session_state.seq_current += 1
                        st.rerun()

                else:

                    if st.button(
                        "🏁 Finish All Questions",
                        use_container_width=True
                    ):
                        st.session_state.seq_completed = True
                        st.rerun()

        else:

            st.warning(
                "Generate the answer to this question before proceeding."
            )

        # =================================================
        # SECTION 2: FINAL REPORT
        # =================================================

        if st.session_state.seq_completed:

            st.divider()
            st.success("🎉 All 8 predefined questions completed!")

            st.markdown("## 📋 Final Q&A Report")

            report_parts = []

            for i in range(TOTAL_QUESTIONS):

                if i in st.session_state.seq_answers:

                    item = st.session_state.seq_answers[i]

                    section = (
                        f"QUESTION {i + 1}\n"
                        f"{item['question']}\n\n"
                        f"AI ANSWER\n"
                        f"{item['answer']}\n\n"
                        f"SOURCES\n"
                    )

                    for source in st.session_state.seq_sources.get(i, []):

                        section += (
                            f"- {source['document']} | "
                            f"Page {source['page']}\n"
                        )

                    report_parts.append(section)

            final_report = "\n\n".join(report_parts)

            st.download_button(
                "⬇️ Download Complete Q&A Report",
                data=final_report,
                file_name="DocuMind_Sequential_QA_Report.txt",
                mime="text/plain",
                use_container_width=True
            )

            with st.expander("📋 View All Completed Questions"):

                for i in range(TOTAL_QUESTIONS):

                    if i in st.session_state.seq_answers:

                        st.markdown(
                            f"**Question {i + 1}:** "
                            f"{st.session_state.seq_answers[i]['question']}"
                        )

                        st.write(
                            st.session_state.seq_answers[i]["answer"]
                        )

        # =================================================
        # SECTION 3: ASK YOUR OWN QUESTION
        # =================================================

        st.divider()

        st.markdown("## 💬 Ask Your Own Question")

        st.write(
            "Have another question that is not included above? "
            "Ask anything related to your uploaded PDF documents."
        )

        with st.form("custom_question_form", clear_on_submit=True):

            custom_question = st.text_area(
                "✍️ Enter your question",
                placeholder=(
                    "Example: What programming languages are mentioned "
                    "in my resume?\n"
                    "Example: Explain the main objectives of the VJH PDF."
                ),
                height=100
            )

            custom_submit = st.form_submit_button(
                "🤖 Generate My Answer",
                use_container_width=True
            )

        if custom_submit:

            if not custom_question.strip():

                st.warning("Please enter a question first.")

            else:

                try:

                    with st.spinner(
                        "Searching your uploaded documents..."
                    ):

                        custom_results = search_chunks(
                            custom_question.strip(),
                            st.session_state.index,
                            st.session_state.chunks,
                            top_k=10
                        )

                        custom_answer = generate_answer(
                            custom_question.strip(),
                            custom_results
                        )

                    custom_sources = []
                    seen_custom_sources = set()

                    for result in custom_results:

                        if isinstance(result, dict):

                            document = result.get(
                                "document",
                                "Unknown document"
                            )

                            page_number = result.get("page", "N/A")

                            source_key = (
                                document,
                                str(page_number)
                            )

                            if source_key not in seen_custom_sources:

                                seen_custom_sources.add(source_key)

                                custom_sources.append({
                                    "document": document,
                                    "page": page_number
                                })

                    new_custom_answer = {
                        "question": custom_question.strip(),
                        "answer": custom_answer,
                        "sources": custom_sources,
                        "time": datetime.now().strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    }

                    st.session_state.custom_qa_history.append(
                        new_custom_answer
                    )

                    st.session_state.chat_history.append({
                        "question": custom_question.strip(),
                        "answer": custom_answer,
                        "time": new_custom_answer["time"]
                    })

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Unable to answer your question: {e}"
                    )

        # DISPLAY CUSTOM QUESTION HISTORY

        if st.session_state.custom_qa_history:

            st.divider()

            st.markdown("### 🧠 Your Additional Questions & Answers")

            for i, item in enumerate(
                reversed(st.session_state.custom_qa_history),
                start=1
            ):

                with st.expander(
                    f"Question {i}: {item['question']}"
                ):

                    st.markdown("**🧠 AI Answer**")
                    st.markdown(item["answer"])

                    st.markdown("**📚 Source Documents**")

                    if item["sources"]:

                        for source in item["sources"]:

                            st.info(
                                f"📄 {source['document']} | "
                                f"Page {source['page']}"
                            )

                    else:

                        st.caption(
                            "No source references were returned."
                        )

                    st.caption(f"Asked on: {item['time']}")

            custom_report = "\n\n".join(
                [
                    f"QUESTION: {item['question']}\n\n"
                    f"ANSWER: {item['answer']}\n\n"
                    f"SOURCES: "
                    + ", ".join(
                        f"{s['document']} - Page {s['page']}"
                        for s in item["sources"]
                    )
                    for item in st.session_state.custom_qa_history
                ]
            )

            st.download_button(
                "⬇️ Download Additional Q&A Report",
                data=custom_report,
                file_name="DocuMind_Additional_QA_Report.txt",
                mime="text/plain",
                use_container_width=True
            )

# =========================================================
# DOCUMENT INTELLIGENCE
# =========================================================

elif page == "🧠 Document Intelligence":

    st.subheader("🧠 Document Intelligence")

    if not st.session_state.documents:
        st.warning("Upload PDF documents first.")

    else:

        document_names = list(st.session_state.documents.keys())

        st.markdown("### 🏷️ Automatic Document Classification")

        selected_document = st.selectbox(
            "Select a document",
            document_names,
            key="classification_select"
        )

        if st.button("🔍 Classify Document", use_container_width=True):

            try:
                chunks = st.session_state.documents[selected_document]["chunks"]

                with st.spinner("Classifying document..."):
                    result = classify_document(selected_document, chunks)

                st.session_state.classification_result = result
                st.session_state.classification_name = selected_document

                st.success("Classification completed!")

            except Exception as e:
                st.error(f"Classification failed: {e}")

        if st.session_state.classification_result is not None:
            st.markdown("### 📋 Classification Result")
            st.write(st.session_state.classification_result)

        st.divider()
        st.markdown("### ⚖️ Compare Two Documents")

        if len(document_names) < 2:
            st.info("Upload at least two documents to compare them.")

        else:

            col1, col2 = st.columns(2)

            with col1:
                doc_a = st.selectbox(
                    "First document",
                    document_names,
                    key="compare_doc_a"
                )

            with col2:
                doc_b = st.selectbox(
                    "Second document",
                    [name for name in document_names if name != doc_a],
                    key="compare_doc_b"
                )

            focus = st.text_input(
                "Comparison focus (optional)",
                placeholder="Example: Education, skills, dates..."
            )

            if st.button("⚖️ Compare Documents", use_container_width=True):

                try:
                    chunks_a = st.session_state.documents[doc_a]["chunks"]
                    chunks_b = st.session_state.documents[doc_b]["chunks"]

                    with st.spinner("Comparing documents..."):
                        result = compare_documents(
                            doc_a,
                            chunks_a,
                            doc_b,
                            chunks_b,
                            focus
                        )

                    st.session_state.comparison_result = result
                    st.success("Comparison completed!")

                except Exception as e:
                    st.error(f"Comparison failed: {e}")

            if st.session_state.comparison_result is not None:
                st.markdown("### 📊 Comparison Result")
                st.write(st.session_state.comparison_result)


# =========================================================
# FULL DOCUMENT ANALYSIS
# =========================================================

elif page == "📑 Full Document Analysis":

    st.subheader("📑 Full Document Analysis")

    if not st.session_state.documents:
        st.warning("Upload PDF documents first.")

    else:

        document_names = list(st.session_state.documents.keys())

        selected = st.selectbox(
            "Select document for complete analysis",
            document_names,
            key="full_analysis_select"
        )

        if st.button("🧠 Analyze Full Document", use_container_width=True):

            try:
                page_data = st.session_state.documents[selected]["pages"]

                with st.spinner("Analyzing the complete document..."):
                    results = analyze_document(
                        selected,
                        page_data,
                        batch_size=4
                    )

                st.session_state.full_analysis_results[selected] = results
                st.success("Full document analysis completed!")

            except Exception as e:
                st.error(f"Analysis failed: {e}")

        if selected in st.session_state.full_analysis_results:

            results = st.session_state.full_analysis_results[selected]

            st.markdown("### 📖 Analysis Report")
            report_parts = []

            for result in results:

                batch_title = f"Batch {result.get('batch', '')}"

                st.markdown(f"#### {batch_title}")
                st.write(result.get("result", ""))

                report_parts.append(
                    f"{batch_title}\n{result.get('result', '')}"
                )

            complete_report = "\n\n".join(report_parts)

            st.download_button(
                "⬇️ Download Full Analysis",
                data=complete_report,
                file_name="DocuMind_Full_Analysis.txt",
                mime="text/plain",
                use_container_width=True
            )


# =========================================================
# INFORMATION EXTRACTION
# =========================================================

elif page == "🔍 Information Extraction":

    st.subheader("🔍 Advanced Information Extraction")

    if not st.session_state.documents:
        st.warning("Please upload PDF documents first.")

    else:

        document_names = list(st.session_state.documents.keys())

        selected = st.selectbox(
            "Select document",
            document_names,
            key="extraction_select"
        )

        if st.button("✨ Extract Information", use_container_width=True):

            try:
                chunks = st.session_state.documents[selected]["chunks"]

                with st.spinner("Extracting structured information..."):
                    result = extract_information(selected, chunks)

                st.session_state.advanced_extraction_result = result
                st.session_state.advanced_extraction_name = selected

                st.success("Information extraction completed!")

            except Exception as e:
                st.error(f"Extraction failed: {e}")

        if (
            st.session_state.advanced_extraction_result is not None
            and st.session_state.advanced_extraction_name == selected
        ):

            result = st.session_state.advanced_extraction_result

            st.markdown("### 📋 Extracted Information")
            st.write(result)

            try:
                excel_file = export_extraction_to_excel(result)

                st.download_button(
                    "⬇️ Download Excel Report",
                    data=excel_file,
                    file_name="DocuMind_Extracted_Information.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

            except Exception as e:
                st.warning(f"Excel export unavailable: {e}")


# =========================================================
# RESUME ATS ANALYZER
# =========================================================

elif page == "📊 Resume ATS Analyzer":

    st.subheader("📊 Resume Intelligence & ATS Analyzer")

    st.write(
        "Upload your resume and compare it with a job description "
        "to identify matching skills and missing keywords."
    )

    resume_file = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"],
        key="ats_resume"
    )

    job_description = st.text_area(
        "Paste Job Description",
        height=220,
        placeholder="Paste the complete job description here..."
    )

    if st.button("🚀 Analyze Resume", use_container_width=True):

        if resume_file is None:
            st.warning("Please upload your resume.")

        elif not job_description.strip():
            st.warning("Please enter a job description.")

        elif not os.getenv("GEMINI_API_KEY"):
            st.error("GEMINI_API_KEY is missing from your .env file.")

        else:

            try:
                import fitz
                from google import genai

                resume_bytes = resume_file.getvalue()

                pdf = fitz.open(
                    stream=resume_bytes,
                    filetype="pdf"
                )

                resume_text = "\n".join(
                    page.get_text() for page in pdf
                )

                pdf.close()

                if not resume_text.strip():
                    st.error("No readable text found in the resume.")

                else:

                    client = genai.Client(
                        api_key=os.getenv("GEMINI_API_KEY")
                    )

                    prompt = f"""
You are an expert ATS resume evaluator.

Analyze the resume against the job description.

RESUME:
{resume_text[:25000]}

JOB DESCRIPTION:
{job_description[:15000]}

Provide:

1. Estimated ATS Match Score out of 100.
2. Matching Skills.
3. Missing Skills and Keywords.
4. Education and Experience Match.
5. Resume Strengths.
6. Areas to Improve.
7. Actionable Recommendations.
8. A short overall assessment.

Be accurate. Do not invent qualifications or experience.
Clearly mention that the score is an estimate, not a real ATS result.
"""

                    with st.spinner("Analyzing resume..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )

                    st.session_state.ats_analysis_result = response.text
                    st.session_state.ats_analysis_name = resume_file.name
                    st.session_state.ats_analysis_jd = job_description

                    st.success("Resume analysis completed!")

            except Exception as e:
                st.error(f"Resume analysis failed: {e}")

    if st.session_state.ats_analysis_result:

        st.markdown("### 📋 ATS Analysis Report")
        st.markdown(st.session_state.ats_analysis_result)

        st.download_button(
            "⬇️ Download ATS Report",
            data=st.session_state.ats_analysis_result,
            file_name="DocuMind_ATS_Report.txt",
            mime="text/plain",
            use_container_width=True
        )


# =========================================================
# MULTI-DOCUMENT COMPARISON
# =========================================================

elif page == "📚 Multi-Document Comparison":

    st.subheader("📚 Multi-Document Intelligence Comparison")

    if len(st.session_state.documents) < 2:
        st.warning("Upload and process at least two PDF documents first.")

    else:

        document_names = list(st.session_state.documents.keys())

        st.write("Compare multiple documents using AI.")

        selected_docs = st.multiselect(
            "Select documents to compare",
            document_names,
            default=document_names[:2]
        )

        if st.button("🧠 Generate Comparison Report", use_container_width=True):

            if len(selected_docs) < 2:
                st.warning("Select at least two documents.")

            elif not os.getenv("GEMINI_API_KEY"):
                st.error("GEMINI_API_KEY is missing.")

            else:

                try:
                    from google import genai

                    client = genai.Client(
                        api_key=os.getenv("GEMINI_API_KEY")
                    )

                    document_content = ""

                    for name in selected_docs:

                        chunks = st.session_state.documents[name]["chunks"]

                        text_content = "\n".join(
                            str(chunk.get("text", chunk))
                            if isinstance(chunk, dict)
                            else str(chunk)
                            for chunk in chunks
                        )

                        document_content += f"""

DOCUMENT NAME: {name}

CONTENT:
{text_content[:12000]}

"""

                    prompt = f"""
You are an expert multi-document research assistant.

Analyze and compare these documents:

{document_content}

Prepare a structured report with:

1. Executive Summary
2. Individual Document Summaries
3. Common Information
4. Key Differences
5. Contradictions or Inconsistencies
6. Important Dates and Timeline
7. Important Facts and Findings
8. Missing Information
9. Overall Conclusion

Use only information present in the documents.
Do not invent facts. Mention when information is unavailable.
Clearly identify the document names supporting your findings.
"""

                    with st.spinner("Generating multi-document report..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )

                    report = response.text

                    st.session_state.multi_document_report = report

                    save_user_report(
                        user["id"],
                        selected_docs,
                        report
                    )

                    st.success("Comparison report generated and saved!")

                except Exception as e:
                    st.error(f"Comparison failed: {e}")

        if st.session_state.multi_document_report:

            st.markdown("### 📊 Multi-Document Analysis Report")
            st.markdown(st.session_state.multi_document_report)

            st.download_button(
                "⬇️ Download Comparison Report",
                data=st.session_state.multi_document_report,
                file_name="DocuMind_Multi_Document_Report.txt",
                mime="text/plain",
                use_container_width=True
            )


# =========================================================
# SAVED REPORT HISTORY
# =========================================================

elif page == "🕘 Saved Report History":

    st.subheader("🕘 Saved Comparison History")

    reports = load_user_reports(user["id"])

    if reports:

        st.success(f"Total saved reports: {len(reports)}")

        for report_id, documents, report_text, created_at in reports:

            with st.expander(f"📑 {documents} | {created_at}"):

                st.markdown(report_text)

                st.download_button(
                    "⬇️ Download This Report",
                    data=report_text,
                    file_name=f"DocuMind_Report_{report_id}.txt",
                    mime="text/plain",
                    key=f"download_history_{report_id}"
                )

    else:
        st.info("No saved comparison reports yet.")


# =========================================================
# CHAT HISTORY
# =========================================================

elif page == "💬 Chat History":

    st.subheader("💬 Chat History")

    if st.session_state.chat_history:

        for i, chat in enumerate(
            reversed(st.session_state.chat_history),
            start=1
        ):

            with st.expander(f"Question {i} | {chat['time']}"):

                st.markdown("**Question:**")
                st.write(chat["question"])

                st.markdown("**AI Answer:**")
                st.write(chat["answer"])

        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()

    else:
        st.info("No questions asked yet.")


# =========================================================
# ABOUT PROJECT
# =========================================================

elif page == "ℹ️ About Project":

    st.subheader("ℹ️ About DocuMind AI")

    st.markdown("""
    ## 📚 DocuMind AI

    **Your Intelligent Multi-Document Research Assistant**

    DocuMind AI is an AI-powered application designed to simplify
    document understanding, information extraction, and research.

    ### 🚀 Key Features

    - 📄 Multiple PDF Upload and Management
    - 💬 Sequential AI Question Answering
    - 🧠 Automatic Document Classification
    - ⚖️ Document Comparison
    - 📑 Full Document Analysis
    - 🔍 Advanced Information Extraction
    - 📊 Resume ATS Analysis
    - 📚 Multi-Document Intelligence
    - 🕘 Saved Report History
    - 🔐 User Login and Registration

    ### 🛠️ Technologies Used

    - Python
    - Streamlit
    - Google Gemini API
    - FAISS
    - Sentence Transformers
    - PyMuPDF
    - SQLite
    - Pandas
    - Excel

    ### 🎯 Project Objective

    To build an intelligent document assistant that helps users
    understand, analyze, compare, and extract useful information
    from multiple documents using AI.

    **Developed as an AI-based academic and portfolio project.**
    """)

    st.divider()
    st.caption("© 2026 DocuMind AI | AI-Powered Document Research Assistant")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    "<center>📚 <b>DocuMind AI</b> | Intelligent Document Research Assistant</center>",
    unsafe_allow_html=True
)