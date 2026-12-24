# 📚 DocuMind AI
### Intelligent Multi-Document Research Assistant

**DocuMind AI** is an AI-powered document research assistant that helps users upload, understand, analyze, compare and extract information from multiple PDF documents using Generative AI and Retrieval-Augmented Generation (RAG).

<p align="center">

[🚀 Live Demo](https://documindai-jneetaw3eeequbomgb5pmb.streamlit.app/) · [📂 GitHub Repository](https://github.com/katravathsindhu7-byte/DocuMind__AI)

</p>

---

## 🚀 Live Application

**Try DocuMind AI:**  
https://documindai-jneetaw3eeequbomgb5pmb.streamlit.app/

## ✨ Key Features

- **AI Assistant:** Ask questions about uploaded documents and receive AI-generated answers.
- **Document Intelligence:** Analyze and compare multiple documents.
- **Full Document Analysis:** Generate structured summaries and detailed document insights.
- **Information Extraction:** Extract important details, dates, numbers and entities from PDFs.
- **Resume ATS Analyzer:** Evaluate resumes against job descriptions and identify skill gaps.
- **Multi-Document Comparison:** Identify similarities, differences, missing information and inconsistencies.
- **Saved Report History:** Access previously generated comparison reports.
- **Chat History:** Review previously asked questions and AI responses.
- **Dashboard:** View application activity and workspace information.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Generative AI | Google Gemini API |
| RAG | Retrieval-Augmented Generation |
| Vector Search | FAISS |
| Embeddings | Sentence Transformers |
| PDF Processing | PyMuPDF |
| Database | SQLite |
| Data Processing | Pandas |
| Visualization | Plotly |

## 🖥️ Application Screenshots

### AI Assistant
![AI Assistant](screenshots/Assistant_AI.png)

### Document Upload
![Document Upload](screenshots/Document_upload.png)

### Documents Uploading
![Documents Uploading](screenshots/documents_uploading.png)

### Full Document Analysis
![Full Document Analysis](screenshots/Full_Document_Analysis.png)

### RAG Architecture
![RAG Architecture](screenshots/DocuMind_RAG_Architecture.png)

## 🧪 Sample Demo Documents

The repository includes fictional PDF documents for testing:

- Academic results sample – Aarav Sharma
- Academic results sample – Riya Verma
- Dummy ATS resume
- Additional demo document

**Disclaimer:** All sample academic records and resumes are fictional demonstration data. They are not official academic records or real personal documents.

## ⚙️ Run Locally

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

### 5. Configure Gemini API key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Keep your API key private. Never upload your `.env` file to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

## 🧠 How It Works

1. Upload one or more PDF documents.
2. Extract and process document text.
3. Generate embeddings for document content.
4. Store and retrieve relevant information using FAISS.
5. Send relevant context to Google Gemini.
6. Generate AI-powered answers, summaries, comparisons and reports.
7. Review saved reports and chat history.

## 🎯 Project Objective

The objective of DocuMind AI is to simplify document research and information retrieval through Generative AI, semantic search and intelligent document processing.

## 👩‍💻 Developed By

**K. Sindhu**  
B.Tech – Computer and Data Science Engineering  
VNR VJIET, Hyderabad

[GitHub Profile](https://github.com/katravathsindhu7-byte)

---

⭐ If you find this project useful, consider giving the repository a star!