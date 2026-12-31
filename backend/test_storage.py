from pathlib import Path
from uuid import uuid4
from supabase_service import upload_cargo_image

# Existing test image
image_path = Path(__file__).resolve().parent.parent / "image" / "test_cargo.jpeg"

if not image_path.exists():
    raise FileNotFoundError(f"Test image not found: {image_path}")

image_bytes = image_path.read_bytes()

# Generate a unique storage filename
filename = f"test-uploads/{uuid4()}.jpeg"

try:
    result = upload_cargo_image(
        image_bytes=image_bytes,
        filename=filename,
        mime_type="image/jpeg"
    )

    print("Image uploaded successfully!")
    print("Storage path:", result)

except Exception as e:
    print("Image upload failed:", e)