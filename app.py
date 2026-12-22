
import os
import sys
from datetime import datetime

import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from src.pdf_processor import extract_text_from_pdf
from src.text_chunker import create_chunks
from src.embeddings import create_vector_store, search_chunks
from src.rag_pipeline import generate_answer
from src.document_analyzer import analyze_document


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    padding: 25px;
    border-radius: 15px;
    background: linear-gradient(120deg, #172554, #2563eb);
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #dbeafe;
    font-size: 16px;
}

.source-card {
    background: #f1f5f9;
    border-left: 4px solid #2563eb;
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

DEFAULTS = {
    "documents": {},
    "chunks": [],
    "index": None,
    "chat_history": [],
    "processed": False,
    "last_processed": None,
    "full_analysis_results": {},
    "analysis_errors": {}
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def rebuild_vector_store():

    all_chunks = []

    for document_name, document_data in (
        st.session_state.documents.items()
    ):

        for chunk in document_data["chunks"]:

            new_chunk = dict(chunk)
            new_chunk["document"] = document_name
            all_chunks.append(new_chunk)

    if not all_chunks:
        st.session_state.chunks = []
        st.session_state.index = None
        st.session_state.processed = False
        return

    index, chunks = create_vector_store(all_chunks)

    st.session_state.index = index
    st.session_state.chunks = chunks
    st.session_state.processed = True
    st.session_state.last_processed = datetime.now()


def process_uploaded_pdfs(uploaded_files):

    if not uploaded_files:
        st.warning("Please upload at least one PDF.")
        return

    progress = st.progress(0)
    status = st.empty()

    new_documents = 0
    failed_documents = 0

    for number, uploaded_file in enumerate(uploaded_files):

        filename = uploaded_file.name

        try:

            if filename in st.session_state.documents:

                status.info(
                    f"{filename} is already processed. Skipping."
                )

                progress.progress(
                    (number + 1) / len(uploaded_files)
                )
                continue

            status.info(
                f"Extracting text from {filename}..."
            )

            # OCR-enabled processor returns two values
            pages, extraction_status = extract_text_from_pdf(
                uploaded_file
            )

            if not pages:

                failed_documents += 1

                st.error(
                    f"No readable text could be extracted from "
                    f"{filename}. Check whether OCR is installed "
                    f"and whether the PDF pages are readable."
                )

                progress.progress(
                    (number + 1) / len(uploaded_files)
                )
                continue

            # Create chunks from extracted pages
            chunks = create_chunks(pages)

            if not chunks:

                failed_documents += 1

                st.warning(
                    f"No text chunks could be created for {filename}."
                )

                progress.progress(
                    (number + 1) / len(uploaded_files)
                )
                continue

            # Save document and OCR information
            st.session_state.documents[filename] = {

                "pages": len(pages),

                "page_data": pages,

                "chunks": chunks,

                "extraction_status": extraction_status,

                "uploaded_at": datetime.now().strftime(
                    "%d %b %Y, %I:%M %p"
                )
            }

            new_documents += 1

            # Show extraction information
            ocr_pages = extraction_status.get(
                "ocr_pages", []
            )

            failed_pages = extraction_status.get(
                "failed_pages", []
            )

            if ocr_pages:

                st.success(
                    f"✅ {filename}: OCR successfully extracted "
                    f"text from {len(ocr_pages)} page(s): "
                    f"{ocr_pages}"
                )

            else:

                st.success(
                    f"✅ {filename}: Normal PDF text extraction "
                    f"completed."
                )

            if failed_pages:

                st.warning(
                    f"⚠️ {filename}: Could not extract text "
                    f"from page(s): {failed_pages}. "
                    f"These pages were excluded."
                )

            progress.progress(
                (number + 1) / len(uploaded_files)
            )

        except Exception as error:

            failed_documents += 1

            st.error(
                f"Error processing {filename}: {error}"
            )

            progress.progress(
                (number + 1) / len(uploaded_files)
            )

    # Rebuild vector database after processing
    try:

        rebuild_vector_store()

        status.success(
            f"Processing completed! "
            f"{new_documents} new document(s) added. "
            f"{failed_documents} document(s) failed."
        )

    except Exception as error:

        status.error(
            f"Vector database creation failed: {error}"
        )


def remove_document(document_name):

    if document_name in st.session_state.documents:

        del st.session_state.documents[document_name]

        st.session_state.full_analysis_results.pop(
            document_name, None
        )

        st.session_state.analysis_errors.pop(
            document_name, None
        )

        rebuild_vector_store()

        st.session_state.chat_history = []


def clear_all_documents():

    st.session_state.documents = {}
    st.session_state.chunks = []
    st.session_state.index = None
    st.session_state.processed = False
    st.session_state.chat_history = []
    st.session_state.last_processed = None
    st.session_state.full_analysis_results = {}
    st.session_state.analysis_errors = {}


def retrieve_sources(results):

    unique_sources = {}

    for result in results:

        key = (
            result.get("document", "Uploaded PDF"),
            result.get("page", "Unknown")
        )

        if key not in unique_sources:

            unique_sources[key] = {
                "document": key[0],
                "page": key[1],
                "text": result.get("text", ""),
                "similarity": result.get(
                    "similarity_score", 0
                )
            }

    return list(unique_sources.values())


def answer_question(question):

    if not st.session_state.processed:

        return (
            "Please upload and process your PDF documents first.",
            []
        )

    results = search_chunks(
        question,
        st.session_state.index,
        st.session_state.chunks,
        top_k=16
    )

    if not results:

        return (
            "No relevant information was found.",
            []
        )

    answer = generate_answer(question, results)

    sources = retrieve_sources(results)

    return answer, sources


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📚 DocuMind AI")

    st.caption(
        "Intelligent Document Research Assistant"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📁 Documents",
            "💬 AI Assistant",
            "📑 Full Document Analysis",
            "🕘 Chat History",
            "ℹ️ About Project"
        ]
    )

    st.divider()

    st.markdown("### 📊 Workspace Status")

    st.metric(
        "Documents",
        len(st.session_state.documents)
    )

    st.metric(
        "Text Chunks",
        len(st.session_state.chunks)
    )

    st.metric(
        "Questions Asked",
        len(st.session_state.chat_history)
    )

    if st.session_state.last_processed:

        st.caption(
            "Last processed: "
            + st.session_state.last_processed.strftime(
                "%d %b %Y, %I:%M %p"
            )
        )


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "🏠 Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>📚 DocuMind AI</h1>
        <p>
        Your intelligent multi-document research assistant.
        Upload PDFs, explore information and get grounded AI answers.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Dashboard Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Documents Uploaded",
        len(st.session_state.documents)
    )

    col2.metric(
        "Text Chunks",
        len(st.session_state.chunks)
    )

    col3.metric(
        "Questions Asked",
        len(st.session_state.chat_history)
    )

    st.divider()

    st.subheader("📤 Upload Your Documents")

    uploaded_files = st.file_uploader(
        "Upload one or multiple PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload multiple PDFs for cross-document analysis."
    )

    if st.button(
        "🚀 Process Documents",
        type="primary",
        use_container_width=True
    ):

        process_uploaded_pdfs(uploaded_files)

    st.divider()

    if st.session_state.processed:

        st.success(
            f"Ready to answer questions from "
            f"{len(st.session_state.documents)} document(s)."
        )

        st.markdown("### 💡 Try asking")

        suggestions = [
            "Summarize my uploaded documents.",
            "What are the important facts in my documents?",
            "Compare information across my documents.",
            "Identify important numbers and dates.",
            "What information is missing from my documents?"
        ]

        for suggestion in suggestions:

            st.markdown(f"- {suggestion}")

    else:

        st.info(
            "Upload your PDF documents and click Process Documents."
        )


# --------------------------------------------------
# DOCUMENT MANAGEMENT
# --------------------------------------------------

elif page == "📁 Documents":

    st.title("📁 Document Management")

    st.write(
        "View, manage and remove your uploaded PDF documents."
    )

    if not st.session_state.documents:

        st.info("No documents uploaded yet.")

    else:

        for name, data in list(
            st.session_state.documents.items()
        ):

            with st.expander(f"📄 {name}"):

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Pages",
                    data["pages"]
                )

                col2.metric(
                    "Chunks",
                    len(data["chunks"])
                )

                col3.metric(
                    "Status",
                    "Processed"
                )

                st.caption(
                    f"Uploaded: {data['uploaded_at']}"
                )

                extraction = data.get(
                    "extraction_status", {}
                )

                ocr_pages = extraction.get(
                    "ocr_pages", []
                )

                failed_pages = extraction.get(
                    "failed_pages", []
                )

                if ocr_pages:

                    st.success(
                        f"OCR used on page(s): {ocr_pages}"
                    )

                else:

                    st.info(
                        "Normal text extraction used."
                    )

                if failed_pages:

                    st.warning(
                        f"Text extraction failed on page(s): "
                        f"{failed_pages}"
                    )

                if st.button(
                    f"🗑️ Remove {name}",
                    key=f"remove_{name}"
                ):

                    remove_document(name)

                    st.success(
                        f"{name} removed."
                    )

                    st.rerun()

        st.divider()

        if st.button("🗑️ Remove All Documents"):

            clear_all_documents()

            st.success("All documents removed.")

            st.rerun()


# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

elif page == "💬 AI Assistant":

    st.title("💬 Ask Your Documents")

    st.caption(
        "Ask questions and receive AI-generated answers "
        "grounded in your uploaded PDFs."
    )

    if not st.session_state.processed:

        st.warning(
            "Please upload and process documents from Dashboard."
        )

    else:

        st.success(
            f"Ready to answer questions from "
            f"{len(st.session_state.documents)} document(s)."
        )

        with st.expander("📚 Uploaded Documents"):

            for name, data in st.session_state.documents.items():

                st.write(
                    f"📄 **{name}** — {data['pages']} pages"
                )

                extraction = data.get(
                    "extraction_status", {}
                )

                if extraction.get("ocr_used"):

                    st.caption(
                        "OCR text extraction was used."
                    )

        if st.button("🧹 Clear Conversation"):

            st.session_state.chat_history = []

            st.rerun()

        for message in st.session_state.chat_history:

            with st.chat_message("user"):

                st.write(message["question"])

            with st.chat_message("assistant"):

                st.markdown(message["answer"])

                if message.get("sources"):

                    with st.expander("📌 View Sources"):

                        for source in message["sources"]:

                            st.markdown(
                                f"**{source['document']} — "
                                f"Page {source['page']}**"
                            )

                            st.caption(
                                "Retrieval similarity: "
                                f"{source['similarity']:.3f}"
                            )

                            st.text(
                                source["text"][:700]
                            )

        question = st.chat_input(
            "Ask a question about your uploaded documents..."
        )

        if question:

            with st.chat_message("user"):

                st.write(question)

            with st.chat_message("assistant"):

                with st.spinner(
                    "Searching documents and generating answer..."
                ):

                    try:

                        answer, sources = answer_question(
                            question
                        )

                        st.markdown(answer)

                        if sources:

                            with st.expander("📌 View Sources"):

                                for source in sources:

                                    st.markdown(
                                        f"**{source['document']} — "
                                        f"Page {source['page']}**"
                                    )

                                    st.caption(
                                        "Retrieval similarity: "
                                        f"{source['similarity']:.3f}"
                                    )

                                    st.text(
                                        source["text"][:700]
                                    )

                        st.session_state.chat_history.append({

                            "question": question,

                            "answer": answer,

                            "sources": sources,

                            "timestamp": datetime.now().strftime(
                                "%d %b %Y, %I:%M %p"
                            )
                        })

                    except Exception as error:

                        st.error(
                            f"Unable to generate answer: {error}"
                        )


# --------------------------------------------------
# FULL DOCUMENT ANALYSIS
# --------------------------------------------------

elif page == "📑 Full Document Analysis":

    st.title("📑 Full Document Analysis")

    st.caption(
        "Analyze every extracted page of a PDF in batches "
        "instead of relying only on semantic top-k retrieval."
    )

    if not st.session_state.documents:

        st.warning(
            "Upload and process PDFs first."
        )

    else:

        document_names = list(
            st.session_state.documents.keys()
        )

        selected_document = st.selectbox(
            "Select a PDF to analyze",
            document_names
        )

        document_data = st.session_state.documents[
            selected_document
        ]

        pages = document_data["page_data"]

        st.info(
            f"Selected: {selected_document} | "
            f"Extracted pages: {len(pages)}"
        )

        extraction = document_data.get(
            "extraction_status", {}
        )

        if extraction.get("ocr_used"):

            st.success(
                "This document contains OCR-extracted text."
            )

        if extraction.get("failed_pages"):

            st.warning(
                f"Some pages could not be extracted: "
                f"{extraction['failed_pages']}"
            )

        st.warning(
            "Full analysis sends extracted document text to Gemini. "
            "Large PDFs may require several API requests."
        )

        if st.button(
            "🔍 Analyze Entire Document",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Analyzing all document pages with Gemini..."
                ):

                    results = analyze_document(
                        selected_document,
                        pages,
                        batch_size=4
                    )

                st.session_state.full_analysis_results[
                    selected_document
                ] = results

                st.session_state.analysis_errors.pop(
                    selected_document, None
                )

                st.success(
                    f"Full analysis completed! "
                    f"{len(results)} batch(es) analyzed."
                )

            except Exception as error:

                st.session_state.analysis_errors[
                    selected_document
                ] = str(error)

                st.error(
                    f"Analysis failed: {error}"
                )

        if selected_document in (
            st.session_state.full_analysis_results
        ):

            st.divider()

            st.subheader(
                "📋 Full Analysis Results"
            )

            results = st.session_state.full_analysis_results[
                selected_document
            ]

            for result in results:

                with st.expander(
                    f"Batch {result['batch']} — "
                    f"Pages {result['pages'][0]} to "
                    f"{result['pages'][-1]}",
                    expanded=True
                ):

                    st.markdown(
                        result["result"]
                    )

            combined_text = "\n\n".join(

                f"Batch {result['batch']}\n"
                f"Pages: {result['pages']}\n\n"
                f"{result['result']}"

                for result in results
            )

            st.download_button(
                "⬇️ Download Full Analysis",
                data=combined_text,
                file_name="DocuMind_Full_Document_Analysis.txt",
                mime="text/plain",
                use_container_width=True
            )

        elif selected_document in (
            st.session_state.analysis_errors
        ):

            st.error(
                st.session_state.analysis_errors[
                    selected_document
                ]
            )


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

elif page == "🕘 Chat History":

    st.title("🕘 Chat History")

    if not st.session_state.chat_history:

        st.info(
            "No questions have been asked yet."
        )

    else:

        st.caption(
            f"{len(st.session_state.chat_history)} "
            "questions in this session."
        )

        for number, message in enumerate(
            reversed(st.session_state.chat_history),
            start=1
        ):

            with st.expander(
                f"Q{number}: {message['question']}"
            ):

                st.caption(
                    message["timestamp"]
                )

                st.markdown("### Answer")

                st.markdown(
                    message["answer"]
                )

                if message.get("sources"):

                    st.markdown("### Sources")

                    for source in message["sources"]:

                        st.write(
                            f"📄 {source['document']} "
                            f"— Page {source['page']}"
                        )


# --------------------------------------------------
# ABOUT PROJECT
# --------------------------------------------------

elif page == "ℹ️ About Project":

    st.title("ℹ️ About DocuMind AI")

    st.markdown("""
### Your Intelligent Multi-Document Research Assistant

DocuMind AI is an AI-powered PDF research application
built using Retrieval-Augmented Generation.

### ✨ Features

- Multiple PDF uploads
- Normal PDF text extraction
- Automatic scanned PDF OCR
- OCR extraction status and failed-page reporting
- Intelligent text chunking
- Semantic search using embeddings
- FAISS vector database
- Gemini-powered question answering
- Multi-document question answering
- Source document and page references
- Full document analysis in batches
- Chat history and document management
- Downloadable analysis results

### 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming | Python |
| PDF Processing | PyMuPDF |
| OCR Engine | Tesseract OCR |
| OCR Integration | Pytesseract |
| Image Processing | Pillow |
| Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| Generative AI | Google Gemini |
| Environment | Python dotenv |

### 🔄 RAG Workflow

1. Upload PDF documents.
2. Detect selectable text or scanned pages.
3. Extract text using PyMuPDF or OCR.
4. Split extracted text into chunks.
5. Generate vector embeddings.
6. Store vectors in FAISS.
7. Retrieve relevant document chunks.
8. Send retrieved context to Gemini.
9. Generate grounded answers with source references.

### 🎯 Project Objective

Make information retrieval from multiple PDF documents
faster, easier and more reliable using Generative AI.
""")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#64748b;">
        📚 <b>DocuMind AI</b> |
        Intelligent Multi-Document Research Assistant
        <br>
        Built with Python, Streamlit, FAISS and Google Gemini
    </div>
    """,
    unsafe_allow_html=True
)
