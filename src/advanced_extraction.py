
import os
import re
import json
from io import BytesIO

import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Check your .env file."
        )

    return genai.Client(api_key=api_key)


def get_document_text(chunks):
    """Convert document chunks into page-labelled source text."""

    pages = []

    for index, chunk in enumerate(chunks or [], start=1):

        if isinstance(chunk, dict):
            content = (
                chunk.get("text")
                or chunk.get("content")
                or chunk.get("page_content")
                or ""
            )

            page = (
                chunk.get("page")
                or chunk.get("page_number")
                or index
            )

        else:
            content = str(chunk)
            page = index

        if content:
            pages.append(
                f"\n[PAGE {page}]\n{content}"
            )

    return "\n".join(pages)


def extract_json(response_text):
    """Safely extract JSON from Gemini's response."""

    cleaned = response_text.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)

        if not match:
            raise ValueError(
                "AI did not return valid JSON. Please try again."
            )

        return json.loads(match.group())


def verify_extracted_grades(data, source_text):
    """
    Keep a grade only if the exact value is supported by
    the extracted source text. Never invent or correct values.
    """

    source_normalized = re.sub(
        r"\s+", " ", source_text.lower()
    )

    for education in data.get("education", []):

        grade = education.get("grade")

        if grade is None:
            continue

        grade_text = str(grade).strip()

        if not grade_text:
            education["grade"] = None
            continue

        # Require the grade to occur in the document text.
        grade_pattern = re.escape(grade_text.lower())

        if not re.search(
            r"(?<![\w.])" + grade_pattern + r"(?![\w.])",
            source_normalized
        ):
            education["grade"] = None
            education["grade_verification"] = (
                "Unverified: exact value not found in source text."
            )
        else:
            education["grade_verification"] = (
                "Value found in extracted source text. "
                "Confirm against the original PDF."
            )

    return data


def extract_information(document_name, chunks):
    """Extract structured information from a PDF."""

    source_text = get_document_text(chunks)

    if not source_text.strip():
        raise ValueError(
            "No readable text found. Please upload a readable PDF."
        )

    prompt = f"""
You are a highly accurate document information extraction system.

DOCUMENT NAME:
{document_name}

SOURCE DOCUMENT TEXT:
{source_text}

TASK:
Extract information that is explicitly present in the source document.

STRICT ACCURACY RULES:

1. NEVER invent names, grades, CGPA, percentages, dates,
   phone numbers, institutions, certifications or project details.

2. Do not guess missing information.

3. If a value is missing or unclear, return null.

4. Preserve numerical values exactly as written.
   Do not change 9.03 into 9.68 or any other number.

5. Do not assume that a person's degree CGPA and diploma CGPA
   are the same.

6. Do not confuse a page number, phone number, year or ID
   with an academic grade.

7. Do not create qualifications or certifications.

8. Include only skills and technologies explicitly mentioned.

9. Every education entry must refer to the correct qualification
   and institution.

10. Use the page labels in the source text for page references.

11. If the document does not clearly contain a grade,
    return null instead of guessing.

12. Do not use external knowledge or assumptions.

Return ONLY valid JSON in this exact structure:

{{
  "document_name": "{document_name}",
  "personal_information": {{
    "name": null,
    "email": null,
    "phone": null,
    "address": null
  }},
  "education": [
    {{
      "qualification": null,
      "institution": null,
      "year": null,
      "grade": null,
      "page": null
    }}
  ],
  "skills": [],
  "certifications": [
    {{
      "name": null,
      "organization": null,
      "year": null,
      "page": null
    }}
  ],
  "projects": [
    {{
      "name": null,
      "description": null,
      "technologies": [],
      "page": null
    }}
  ],
  "important_dates": [],
  "amounts_and_numbers": [],
  "missing_information": [],
  "observations": []
}}
"""

    client = get_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    result = extract_json(response.text)

    if not isinstance(result, dict):
        raise ValueError("Unexpected AI response format.")

    result.setdefault("document_name", document_name)
    result.setdefault("personal_information", {})
    result.setdefault("education", [])
    result.setdefault("skills", [])
    result.setdefault("certifications", [])
    result.setdefault("projects", [])
    result.setdefault("important_dates", [])
    result.setdefault("amounts_and_numbers", [])
    result.setdefault("missing_information", [])
    result.setdefault("observations", [])

    result = verify_extracted_grades(result, source_text)

    return result


def create_extraction_dataframe(result):
    """Convert extracted information into Excel-friendly rows."""

    rows = []

    personal = result.get("personal_information", {})

    for key, value in personal.items():
        rows.append({
            "Section": "Personal Information",
            "Field": key,
            "Value": value
        })

    for item in result.get("education", []):
        for key, value in item.items():
            rows.append({
                "Section": "Education",
                "Field": key,
                "Value": value
            })

    for skill in result.get("skills", []):
        rows.append({
            "Section": "Skills",
            "Field": "Skill",
            "Value": skill
        })

    for item in result.get("certifications", []):
        for key, value in item.items():
            rows.append({
                "Section": "Certifications",
                "Field": key,
                "Value": value
            })

    for item in result.get("projects", []):
        for key, value in item.items():
            rows.append({
                "Section": "Projects",
                "Field": key,
                "Value": (
                    ", ".join(value)
                    if isinstance(value, list)
                    else value
                )
            })

    for section in [
        "important_dates",
        "amounts_and_numbers",
        "missing_information",
        "observations"
    ]:
        for item in result.get(section, []):
            rows.append({
                "Section": section,
                "Field": section,
                "Value": (
                    json.dumps(item, ensure_ascii=False)
                    if isinstance(item, (dict, list))
                    else item
                )
            })

    return pd.DataFrame(rows)


def export_extraction_to_excel(result):
    """Export extracted information to an Excel workbook."""

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        personal = pd.DataFrame(
            [result.get("personal_information", {})]
        )
        personal.to_excel(
            writer,
            sheet_name="Personal Information",
            index=False
        )

        pd.DataFrame(
            result.get("education", [])
        ).to_excel(
            writer,
            sheet_name="Education",
            index=False
        )

        pd.DataFrame({
            "Skill": result.get("skills", [])
        }).to_excel(
            writer,
            sheet_name="Skills",
            index=False
        )

        pd.DataFrame(
            result.get("certifications", [])
        ).to_excel(
            writer,
            sheet_name="Certifications",
            index=False
        )

        pd.DataFrame(
            result.get("projects", [])
        ).to_excel(
            writer,
            sheet_name="Projects",
            index=False
        )

        pd.DataFrame(
            create_extraction_dataframe(result)
        ).to_excel(
            writer,
            sheet_name="Complete Extraction",
            index=False
        )

    output.seek(0)
    return output.getvalue()
