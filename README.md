# 📚 DocuMind AI — Intelligent Multi-Document Research Assistant

DocuMind AI is an AI-powered document research assistant that allows users to upload multiple PDF documents, ask natural-language questions, and receive context-aware answers grounded in the uploaded content.

It combines Retrieval-Augmented Generation (RAG), OCR, semantic search, vector indexing, and Generative AI to make document analysis faster and more accessible.

## 🚀 Key Features

- **Multi-PDF Upload:** Upload and manage multiple PDF documents.
- **OCR Support:** Extract text from scanned PDFs using Tesseract OCR.
- **Intelligent Document Search:** Retrieve relevant information using semantic similarity.
- **AI-Powered Question Answering:** Generate answers using Google Gemini.
- **Source-Based Responses:** Display document names and page references.
- **Full Document Analysis:** Analyze extracted pages in batches instead of relying only on top-k retrieval.
- **Cross-Document Reasoning:** Compare information across uploaded documents.
- **Chat History:** Review previous questions and answers.
- **Document Management:** Remove documents and update the searchable index.

## 🧠 Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| PDF Processing | PyMuPDF |
| OCR | Tesseract OCR |
| Environment Management | Python venv |
| Configuration | python-dotenv |

## ⚙️ System Architecture

1. Upload PDF documents.
2. Extract text using PyMuPDF.
3. Apply OCR using Tesseract when required.
4. Split extracted text into manageable chunks.
5. Generate semantic embeddings using Sentence Transformers.
6. Store and search vectors using FAISS.
7. Retrieve relevant document passages.
8. Send retrieved context to Google Gemini.
9. Generate answers with document and page references.

## 📂 Project Structure

```text
DocuMind_AI/
├── data/
│   └── sample_pdfs/
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py
│   ├── text_chunker.py
│   ├── embeddings.py
│   ├── rag_pipeline.py
│   └── document_analyzer.py
├── screenshots/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/katravathsindhu7-byte/DocuMind_AI.git
cd DocuMind_AI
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
python -m pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your actual API key or `.env` file to GitHub.

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL shown in your terminal.

**Additional requirement:** Install Tesseract OCR separately and configure its executable path if it is not detected automatically.

## 🧪 Tested Capabilities

- Resume information extraction.
- Academic document analysis.
- OCR handling for scanned acknowledgements.
- Multi-document academic information comparison.
- Source and page reference identification.
- Handling of missing, unreadable and conflicting information.

## 🔮 Future Enhancements

- Cloud deployment.
- Support for additional document formats.
- Improved OCR accuracy and multilingual document processing.
- User authentication and persistent document storage.
- Automated evaluation of answer accuracy and retrieval quality.

## 👩‍💻 Developer

**Katravath Sindhu**  
B.Tech — Computer and Data Science Engineering  
VNR Vignana Jyothi Institute of Engineering and Technology

GitHub: [katravathsindhu7-byte](https://github.com/katravathsindhu7-byte)

---

*Built as an AI-powered document intelligence project using Python, RAG, OCR, FAISS and Google Gemini.*