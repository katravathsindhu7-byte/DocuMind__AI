
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def build_analysis_prompt(document_name, batch_number,
                          total_batches, pages):

    page_context = []

    for page in pages:
        page_context.append(
            f"\n--- SOURCE PAGE {page['page']} ---\n"
            f"{page.get('text', '')}\n"
        )

    context = "\n".join(page_context)

    return f"""
You are DocuMind AI, an expert multi-purpose document
analysis assistant.

Analyze the actual content of the supplied PDF pages.
Do NOT assume that every document belongs to a particular
category or contains a particular type of information.

DOCUMENT NAME:
{document_name}

BATCH:
{batch_number} of {total_batches}

SOURCE PAGES:
{context}

YOUR TASK:

First identify the document type based on its actual contents.

Possible document types include:
- Academic marks memo or semester results
- Resume or CV
- Scholarship acknowledgement
- Identity or application document
- Certificate
- Invoice or receipt
- Technical document
- Competition or problem statement document
- Other document

Then analyze the document according to its actual type.

ACADEMIC DOCUMENT RULES:

If the document contains academic information:

1. Extract the student's name if available.
2. Extract institution and course.
3. Extract examination year or academic year.
4. Extract CGPA separately from SGPA.
5. Associate every SGPA with its EXACT semester heading.
6. Preserve headings exactly as printed, such as:
   "II Year - I Semester"
   "II Year - II Semester"
7. Extract semester credits and cumulative credits separately.
8. Extract backlog information only when explicitly stated.
9. Report subjects, grades and results when available.
10. Identify missing semester results without inventing them.

RESUME RULES:

If the document is a resume:
- Extract education, institutions, qualifications and skills.
- Preserve academic values exactly as printed.
- Do not assume a resume value is independently verified.

ACKNOWLEDGEMENT RULES:

If the document is an acknowledgement:
- Extract applicant details and application information.
- Distinguish application submission from approval.
- Never claim scholarship approval unless explicitly stated.
- Mark unreadable OCR values as unreadable.

GENERAL ACCURACY RULES:

- Use only information present in the supplied pages.
- Never introduce unrelated topics.
- Do not assume the document contains competition problems.
- Do not invent names, numbers, dates, grades or descriptions.
- Preserve exact source page numbers.
- Distinguish missing information from unreadable information.
- Do not mix Diploma and B.Tech academic records.
- Never interchange SGPA, CGPA, credits and grades.
- If a value is unclear, state that it cannot be reliably extracted.
- Do not use outside knowledge to fill missing information.

BATCH RULES:

- Analyze every supplied page.
- Include the source page number for every important finding.
- Do not claim that this batch represents the entire document
  unless it actually contains all document pages.
- Do not omit relevant information because it seems unimportant.
- If the supplied pages contain no relevant information,
  explain that accurately.

OUTPUT FORMAT:

# Document Analysis

## 1. Document Identification
- Document name:
- Document type:
- Pages analyzed:

## 2. Main Information
Summarize the actual contents of the document.

## 3. Extracted Details
Present relevant extracted information in clear sections.

## 4. Academic Results
If applicable, provide a table with:
- Exact semester heading
- SGPA
- Credits earned
- Total credits
- Source page

Report CGPA separately.

## 5. Missing or Unreadable Information
List information that is absent, unclear or unreadable.

## 6. Important Observations
Include only observations supported by the source pages.

## 7. Sources
Mention exact source page numbers.

Return a factual, well-structured analysis based only on
the supplied document content.
"""


def analyze_document(document_name, pages, batch_size=4):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Check your .env file."
        )

    if not pages:
        raise ValueError(
            "No extracted pages are available."
        )

    if batch_size < 1:
        raise ValueError(
            "Batch size must be at least 1."
        )

    client = genai.Client(api_key=api_key)

    batch_results = []

    total_batches = (
        len(pages) + batch_size - 1
    ) // batch_size

    for batch_number, start in enumerate(
        range(0, len(pages), batch_size),
        start=1
    ):

        batch = pages[start:start + batch_size]

        prompt = build_analysis_prompt(
            document_name,
            batch_number,
            total_batches,
            batch
        )

        response = None
        last_error = None

        for attempt in range(3):

            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt
                )

                if response.text and response.text.strip():
                    break

            except Exception as error:

                last_error = error

                if attempt < 2:
                    error_message = str(error).lower()

                    temporary_error = any(
                        term in error_message
                        for term in [
                            "503", "429", "500",
                            "502", "504",
                            "unavailable",
                            "overloaded",
                            "rate limit",
                            "timeout"
                        ]
                    )

                    if temporary_error:
                        time.sleep(2 ** (attempt + 1))
                    else:
                        raise

        if response is None:
            raise RuntimeError(
                f"Gemini failed on batch {batch_number}: "
                f"{last_error}"
            )

        if not response.text or not response.text.strip():
            raise RuntimeError(
                f"No response received for batch {batch_number}."
            )

        batch_results.append({
            "batch": batch_number,
            "pages": [
                page["page"] for page in batch
            ],
            "result": response.text.strip()
        })

    return batch_results
