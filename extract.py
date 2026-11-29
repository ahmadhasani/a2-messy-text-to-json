
from google.genai import types
import sys
import json
import os

from dotenv import load_dotenv
from google import genai
from pydantic import ValidationError

from schema import Extracted


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
MAX_ATTEMPTS = 3


def load_prompt(input_text):
    with open("prompts/extract.txt", "r", encoding="utf-8") as file:
        prompt = file.read()

    return prompt.replace("{input_text}", input_text)



def ask_gemini(prompt):
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Extracted
        )
    )

    return response.text



def extract_job_post(input_text):
    prompt = load_prompt(input_text)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response_text = ask_gemini(prompt)

            data = json.loads(response_text)

            extracted = Extracted.model_validate(data)

            return extracted.model_dump()

        except (json.JSONDecodeError, ValidationError) as error:
            print(
                f"Attempt {attempt} failed: {error}",
                file=sys.stderr
            )

            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    "Failed to extract valid job information after 3 attempts."
                )

            prompt += f"""

Your previous response failed validation.

Validation error:
{error}

Previous response:
{response_text}

Please correct the errors and return valid JSON.
"""



def main():
    if len(sys.argv) < 2:
        print("Usage: uv run extract.py \"job post text\"", file=sys.stderr)
        sys.exit(1)

    input_text = sys.argv[1]

    if not input_text.strip():
        result = Extracted().model_dump()
        print(json.dumps(result, indent=2))
        return

    try:
        result = extract_job_post(input_text)
        print(json.dumps(result, indent=2))

    except Exception as error:
        print(f"Extraction failed: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
