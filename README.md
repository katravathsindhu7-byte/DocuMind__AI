# 📚 DocuMind AI
### Intelligent Multi-Document Research Assistant

DocuMind AI is an AI-powered document research assistant that helps users upload, search, analyze, compare, and extract information from PDF documents using Retrieval-Augmented Generation (RAG) and Google Gemini.

## 🚀 Features

### 📄 1. Document Management
- Upload and manage multiple PDF documents.
- Extract document text.
- Split extracted content into searchable chunks.
- Build a semantic search index.

### 💬 2. AI Assistant
- Ask questions about uploaded documents.
- Sequential question-and-answer workflow.
- Custom questions with document-grounded responses.
- Retrieve relevant document content for answers.

### 🧠 3. Document Intelligence
- AI-powered document classification.
- Compare selected documents.

### 📑 4. Full Document Analysis
- Generate detailed document summaries.
- Analyze complete documents using AI.

### 🔍 5. Information Extraction
- Extract structured information from PDFs.
- Display extracted information.
- Export extraction results to Excel.

### 📊 6. Resume ATS Analyzer
- Analyze resumes against job descriptions.
- Generate AI-powered resume evaluation.

### 📚 7. Multi-Document Comparison
- Compare information across multiple documents.
- Generate consolidated AI analysis.

### 🕘 8. Saved Report History
- Access previously saved analysis reports.

### 💬 9. Chat History
- Review previous AI conversations.

### 📊 10. Analytics Dashboard
- View document and workspace statistics.

### ℹ️ 11. About Project
- Explore project information and technology details.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| Google Gemini API | Generative AI |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| PyMuPDF | PDF text extraction |
| SQLite | User authentication and report storage |
| Pandas | Data processing |
| Plotly | Interactive visualizations |
| OpenPyXL | Excel report export |

## 🧠 RAG Architecture

![DocuMind RAG Architecture](screenshots/DocuMind_RAG_Architecture.png)

### Workflow

1. Upload PDF documents.
2. Extract text from PDFs.
3. Divide text into smaller chunks.
4. Generate semantic embeddings.
5. Store and index embeddings using FAISS.
6. Retrieve relevant document chunks for a question.
7. Send retrieved context to Google Gemini.
8. Generate document-grounded answers.

## 📸 Application Screenshots

### AI Assistant
![AI Assistant](screenshots/Assistant_AI.png)

### Document Upload
![Document Upload](screenshots/Document_upload.png)

### Multiple Document Upload
![Multiple Document Upload](screenshots/documents_uploading.png)

### Full Document Analysis
![Full Document Analysis](screenshots/Full_Document_Analysis.png)

### Detailed Analysis Results
![Analysis Results](screenshots/full_doc_analysis.png)

### Dashboard
![Dashboard](screenshots/Screenshot%202026-12-22%20183627.png)

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/katravathsindhu7-byte/DocuMind__AI.git
cd DocuMind__AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or expose your API key.

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📁 Project Structure

```text
DocuMind__AI/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── src/
│   ├── advanced_extraction.py
│   ├── document_analyzer.py
│   ├── document_intelligence.py
│   ├── embeddings.py
│   ├── pdf_processor.py
│   ├── rag_pipeline.py
│   └── text_chunker.py
│
└── screenshots/
    ├── Assistant_AI.png
    ├── Document_upload.png
    ├── DocuMind_RAG_Architecture.png
    └── ...
```

## 🎯 Project Objective

To simplify document research by bringing PDF processing, semantic search, retrieval-augmented generation, document intelligence, information extraction, and AI-powered analysis into one application.

## 👩‍💻 Developer

**K. Sindhu**

B.Tech – Computer and Data Science Engineering  
VNR VJIET, Hyderabad

GitHub: [katravathsindhu7-byte](https://github.com/katravathsindhu7-byte)

---

⭐ If you find this project interesting, consider giving the repository a star!
