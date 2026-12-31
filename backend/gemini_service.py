
import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY

# Connect to Gemini
client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

# Allowed damage categories
DAMAGE_CATEGORIES = [
    "No Visible Damage",
    "Dented Packaging",
    "Torn Packaging",
    "Broken Packaging",
    "Water Damage",
    "Crushed Packaging",
    "Leakage/Spillage",
    "Other Visible Damage"
]

# Allowed severity levels
SEVERITY_LEVELS = [
    "Low",
    "Medium",
    "High",
    "Critical"
]


def analyze_cargo_image(image_bytes, mime_type):
    """
    Analyse a cargo image using Gemini Vision API.
    Returns a structured damage assessment.
    """

    prompt = """
    You are a cargo packaging damage inspection assistant.

    Carefully inspect the uploaded cargo image.

    Identify the most visible primary damage category from:
    - No Visible Damage
    - Dented Packaging
    - Torn Packaging
    - Broken Packaging
    - Water Damage
    - Crushed Packaging
    - Leakage/Spillage
    - Other Visible Damage

    Assign one severity level:
    - Low: Minor visible cosmetic damage.
    - Medium: Noticeable packaging damage.
    - High: Serious damage that may affect cargo protection.
    - Critical: Severe visible damage, major breakage or leakage.

    Rules:
    1. Use only evidence visible in the image.
    2. Do not claim hidden contents are damaged without evidence.
    3. If the image is unclear or does not show cargo,
       use Other Visible Damage and request manual inspection.
    4. Give a confidence estimate between 0 and 1.
    5. Be conservative when assigning Critical severity.
    6. Provide a practical inspection recommendation.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            ),
            prompt
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "damage_category": {
                        "type": "STRING",
                        "enum": DAMAGE_CATEGORIES
                    },
                    "severity_level": {
                        "type": "STRING",
                        "enum": SEVERITY_LEVELS
                    },
                    "prediction_confidence": {
                        "type": "NUMBER"
                    },
                    "inspection_recommendation": {
                        "type": "STRING"
                    }
                },
                "required": [
                    "damage_category",
                    "severity_level",
                    "prediction_confidence",
                    "inspection_recommendation"
                ]
            }
        )
    )

    result = json.loads(response.text)

    # Validate confidence range
    confidence = float(result["prediction_confidence"])
    if not 0 <= confidence <= 1:
        raise ValueError("Invalid confidence returned by Gemini")

    # Validate category and severity
    if result["damage_category"] not in DAMAGE_CATEGORIES:
        raise ValueError("Invalid damage category")

    if result["severity_level"] not in SEVERITY_LEVELS:
        raise ValueError("Invalid severity level")

    return result
