# 📑 DocuMind AI – Intelligent Multi-Document Research Assistant

An AI-powered document intelligence application that helps users upload, search, analyze, and understand PDF documents using Retrieval-Augmented Generation (RAG) and Google Gemini.

## 🚀 Key Features

- Multiple PDF document uploads.
- PDF text extraction and OCR support.
- AI-powered document question answering.
- Retrieval-Augmented Generation (RAG).
- Semantic document search.
- Source-grounded answers.
- Full document analysis using batch processing.
- Document summarization and information extraction.
- Interactive chat interface.
- Document research and analysis.

## 🛠️ Technology Stack

- Python
- Streamlit
- Google Gemini API
- Retrieval-Augmented Generation (RAG)
- PDF text extraction
- Tesseract OCR
- Semantic search and embeddings

## 🏗️ RAG Architecture

![DocuMind RAG Architecture](screenshots/DocuMind_RAG_Architecture.png)

**Workflow:**

1. Upload PDF documents.
2. Extract text and perform OCR when required.
3. Split documents into smaller chunks.
4. Generate embeddings.
5. Retrieve relevant document content.
6. Send relevant context to Google Gemini.
7. Generate answers grounded in document content.

## 📸 Application Screenshots

### 1. AI Assistant

![AI Assistant](screenshots/Assistant_AI.png)

### 2. Document Upload

![Document Upload](screenshots/Document_upload.png)

### 3. Multiple Document Upload

![Documents Uploading](screenshots/documents_uploading.png)

### 4. Full Document Analysis

![Full Document Analysis](screenshots/Full_Document_Analysis.png)

### 5. Detailed Document Analysis

![Full Document Analysis Results](screenshots/full_doc_analysis.png)

### 6. Application Dashboard

![Dashboard](screenshots/Screenshot%202026-12-22%20183627.png)

### 7. Document Analysis Interface

![Analysis Interface](screenshots/Screenshot%202026-12-22%20184123.png)

### 8. Application Interface

![Application Interface](screenshots/Screenshot%202026-12-22%20184210.png)

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/katravathsindhu7-byte/DocuMind__AI.git
cd DocuMind__AI
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your `.env` file with your Google Gemini API key:

```env
GOOGLE_API_KEY=your_api_key_here
```

## ▶️ Run the Application

```bash
streamlit run app.py
```

## 🎯 Project Objective

To simplify document research by combining document extraction, OCR, semantic retrieval, and generative AI into a single intelligent application.

## 👩‍💻 Developer

**K. Sindhu**

B.Tech – Computer and Data Science Engineering  
VNR VJIET, Hyderabad

GitHub: [katravathsindhu7-byte](https://github.com/katravathsindhu7-byte)