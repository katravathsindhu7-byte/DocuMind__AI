
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def generate_answer(question, retrieved_chunks):
    if not retrieved_chunks:
        return "I could not find relevant information in the uploaded documents."

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Please check your .env file."
        )

    context_parts = []

    for number, chunk in enumerate(retrieved_chunks, start=1):
        document = chunk.get("document", "Uploaded PDF")
        page = chunk.get("page", "Unknown")
        content = chunk.get("text", "")

        context_parts.append(
            f"[SOURCE {number}]\n"
            f"Document: {document}\n"
            f"Page: {page}\n"
            f"Content:\n{content}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are DocuMind AI, an accurate document research assistant.

Answer the user's question using ONLY the retrieved document context.

USER QUESTION:
{question}

RETRIEVED DOCUMENT CONTEXT:
{context}

STRICT RULES:
1. Never invent facts, names, dates, numbers, or qualifications.
2. Do not use outside knowledge to fill missing information.
3. If the answer is not available, clearly say:
   "The uploaded documents do not contain enough information to answer this question."
4. Give a clear, direct and well-structured answer.
5. Cite important claims using source labels such as [SOURCE 1].
6. Do not cite a source unless it supports the claim.
7. If documents disagree, explain the disagreement.
8. Distinguish explicitly stated facts from assumptions.
9. Do not repeat irrelevant document content.

Provide the answer in readable Markdown.
"""

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    answer = response.text

    if not answer:
        return "Gemini did not return an answer. Please try again."

    return answer
