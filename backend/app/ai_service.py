import os
import json

from google import genai
from google.genai import types


def enabled():
    """Check whether the Gemini API key is available."""
    return bool(os.getenv("GEMINI_API_KEY"))


def get_client():
    """Create a Gemini API client."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Photo recognition requires GEMINI_API_KEY in your .env file."
        )

    return genai.Client(api_key=api_key)


def generate_json(contents):
    """Send a request to Gemini and return its JSON response."""
    client = get_client()

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json"
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return json.loads(response.text)


def recognize_photo(path):
    """Identify foods in an uploaded image and estimate their portions."""

    image_bytes = path.read_bytes()

    suffix = path.suffix.lower()

    if suffix == ".png":
        mime_type = "image/png"
    elif suffix == ".webp":
        mime_type = "image/webp"
    else:
        mime_type = "image/jpeg"

    prompt = """
    Identify the visible food items in this image.

    Return JSON in this exact structure:
    {
        "foods": [
            {
                "name": "Food name",
                "estimated_grams": 100
            }
        ],
        "notes": "Mention any uncertainty in identification or portion size."
    }

    Estimate the portion weight in grams.
    Do not claim that the weight is exact.
    If multiple foods are visible, identify each separately.
    """

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type=mime_type
    )

    return generate_json([prompt, image_part])


def estimate_unknown(name, grams):
    """Estimate nutrition for a food not found in the database."""

    if not enabled():
        return None

    prompt = f"""
    Estimate the nutritional values for {name} in a serving of {grams} grams.

    Return only JSON in this structure:
    {{
        "category": "Food category",
        "nutrients": {{
            "calories": 0,
            "protein": 0,
            "carbohydrates": 0,
            "fat": 0,
            "fibre": 0,
            "sugar": 0,
            "saturated_fat": 0,
            "sodium": 0,
            "calcium": 0,
            "iron": 0,
            "potassium": 0,
            "vitamin_c": 0
        }},
        "note": "Explain that these are estimated values, not verified database values."
    }}

    Give reasonable estimates for the requested serving size.
    Use kcal for calories and grams for other nutrients,
    except sodium, calcium, iron, potassium and vitamin C,
    which should be in milligrams.
    Mention uncertainty in the note.
    """

    return generate_json(prompt)