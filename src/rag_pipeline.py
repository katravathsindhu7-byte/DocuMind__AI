
import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def build_document_context(retrieved_chunks):
    """Build source-labelled context from retrieved document chunks."""

    context_parts = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        document = chunk.get("document", "Unknown document")
        page = chunk.get("page", "Unknown page")
        text = chunk.get("text", "")

        if not text:
            continue

        context_parts.append(
            f"""
SOURCE {index}
Document: {document}
Page: {page}

Extracted content:
{text}
"""
        )

    return "\n\n".join(context_parts)


def build_prompt(question, document_context):
    """Create a strict, source-grounded prompt for Gemini."""

    return f"""
You are DocuMind AI, an accurate multi-document research assistant.

Your task is to answer the user's question using ONLY the supplied
document excerpts.

USER QUESTION:
{question}

DOCUMENT EXCERPTS:
{document_context}

STRICT ACCURACY RULES:

1. SOURCE GROUNDING
- Use only facts explicitly supported by the supplied excerpts.
- Never invent names, dates, marks, grades, institutions, or numbers.
- Mention the exact document filename and page number for important facts.
- If information is unavailable, say "Not found in the retrieved documents."

2. FIELD-AWARE COMPARISON
- Compare values only when they represent the SAME semantic field.
- Never compare unrelated fields just because their values look similar.
- For example, a Bank Account Number must NEVER be compared with a CGPA.
- An application number must NEVER be compared with an examination number.
- A date of birth must NEVER be compared with an application date.
- A course year must NEVER be treated as an academic semester.

3. QUALIFICATION SEPARATION
Keep these qualifications strictly separate:
- SSC
- Diploma
- B.Tech

Never transfer a CGPA, SGPA, institution, course, or credits
from one qualification to another.

A Diploma CGPA and a B.Tech CGPA are different academic fields.

4. SEMESTER ACCURACY
- Preserve the exact semester heading appearing in the source.
- Associate every SGPA with its own exact semester heading.
- Never interchange SGPA and CGPA.
- Never infer a missing semester result from another semester.
- Do not invent total credits or backlog counts.

5. CONFLICT DETECTION
A genuine conflict exists only when:
- Two or more sources explicitly describe the same field,
- They refer to the same qualification or academic record,
- And they report different values.

For each genuine conflict, report:
- Field name
- Qualification, if applicable
- Value in each document
- Exact document filename
- Page number

If another document does not contain that field, label it
"Not available" rather than calling it a conflict.

6. OCR AND UNREADABLE VALUES
- Treat OCR-extracted text as potentially imperfect.
- If a value is garbled, label it "Unreadable OCR text".
- Preserve the original extracted text when useful.
- Never guess what an unreadable number or account identifier means.
- Never use unreadable text as evidence of an academic conflict.

7. MISSING INFORMATION
Clearly distinguish:
- Not present in the document
- Not found in the retrieved excerpts
- Unreadable or unclear text
- Conflicting values

8. RESPONSE FORMAT
Use clear headings, tables, and bullet points when useful.
Keep facts separate from assumptions.
Do not claim that an acknowledgement proves approval.
Do not declare one conflicting value correct unless the documents
provide sufficient evidence.

FINAL CHECK BEFORE ANSWERING:
Verify that every compared value belongs to the same field,
same qualification, and same relevant academic record.

Now answer the user's question accurately.
"""


def generate_answer(question, retrieved_chunks):
    """
    Generate a source-grounded answer from retrieved document chunks.
    Compatible with the existing app.py call:
    generate_answer(question, retrieved_chunks)
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return (
            "GEMINI_API_KEY is missing. "
            "Please check your .env file."
        )

    if not retrieved_chunks:
        return (
            "No relevant document information was retrieved. "
            "Please upload or reprocess your documents."
        )

    document_context = build_document_context(retrieved_chunks)

    if not document_context.strip():
        return "The retrieved documents contain no readable text."

    prompt = build_prompt(question, document_context)

    try:
        client = genai.Client(api_key=api_key)

        # Retry temporary API failures.
        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt
                )

                answer = response.text

                if answer and answer.strip():
                    return answer.strip()

                return (
                    "The AI returned an empty response. "
                    "Please try asking the question again."
                )

            except Exception as error:
                error_message = str(error).lower()

                temporary_error = any(
                    term in error_message
                    for term in [
                        "503",
                        "429",
                        "500",
                        "502",
                        "504",
                        "unavailable",
                        "overloaded",
                        "rate limit",
                        "deadline exceeded",
                        "timeout"
                    ]
                )

                if temporary_error and attempt < max_attempts - 1:
                    time.sleep(2 ** (attempt + 1))
                    continue

                raise

    except Exception as error:
        print(f"DocuMind AI error: {error}")

        return (
            "Unable to generate an answer because the AI service "
            "encountered an error.\n\n"
            "Please try again in a moment. If the problem continues, "
            "check your internet connection and Gemini API availability."
        )
