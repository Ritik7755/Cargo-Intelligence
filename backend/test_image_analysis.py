
import os
from gemini_service import analyze_cargo_image

# Get the main project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Image location
IMAGE_PATH = os.path.join(
    BASE_DIR,
    "image",
    "test_cargo.jpeg"
)

# Check image exists
if not os.path.exists(IMAGE_PATH):
    raise FileNotFoundError(
        f"Image not found: {IMAGE_PATH}"
    )

# Read image
with open(IMAGE_PATH, "rb") as image_file:
    image_bytes = image_file.read()

# Send image to Gemini
result = analyze_cargo_image(
    image_bytes=image_bytes,
    mime_type="image/jpeg"
)

print("\nCARGO DAMAGE ANALYSIS")
print("---------------------")

for key, value in result.items():
    print(f"{key}: {value}")
