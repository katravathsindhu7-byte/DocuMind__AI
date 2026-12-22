# 📑 DocuMind AI – Intelligent Multi-Document Research Assistant

DocuMind AI is an AI-powered document intelligence application that allows users to upload multiple PDF documents, extract information, perform OCR, and receive accurate, context-aware answers using Retrieval-Augmented Generation (RAG).

## 🚀 Key Features

- Multi-PDF document upload and processing.
- PDF text extraction and OCR support.
- Intelligent question answering using RAG.
- Semantic search with vector embeddings.
- Source-grounded answers with document references.
- Full document analysis with batch processing.
- Multi-document research and summarization.
- Chat history management.
- Streamlit-based interactive interface.

## 🛠️ Technology Stack

- Python
- Streamlit
- Google Gemini API
- LangChain
- Vector Database
- FAISS
- PyPDF
- Tesseract OCR

## 🏗️ Project Architecture

1. Document Upload
2. PDF Text Extraction
3. OCR Processing
4. Text Chunking
5. Embedding Generation
6. Vector Database Storage
7. Semantic Retrieval
8. Gemini-Powered Answer Generation
9. Source-Based Responses

## 📸 Application Screenshots

### Document Question Answering
![Document Q&A](screenshots/Screenshot%202026-12-22%20183627.png)

### Full Document Analysis
![Full Document Analysis](screenshots/Screenshot%202026-12-22%20184123.png)

### Application Interface
![DocuMind AI Interface](screenshots/Screenshot%202026-12-22%20184210.png)

## ⚙️ Installation

```bash
git clone https://github.com/katravathsindhu7-byte/DocuMind_AI.git
cd DocuMind_AI

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file and configure your Gemini API key.

```env
GOOGLE_API_KEY=your_api_key_here
```

## ▶️ Run the Application

```bash
streamlit run app.py
```

## 🎯 Project Objective

To build an intelligent document research assistant that reduces manual document reading and enables users to retrieve, analyze, and understand information from multiple documents efficiently.

## 👩‍💻 Developer

**K. Sindhu**

B.Tech – Computer and Data Science Engineering

VNR VJIET, Hyderabad

GitHub: [katravathsindhu7-byte](https://github.com/katravathsindhu7-byte)