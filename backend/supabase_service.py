from supabase import create_client
from config import SUPABASE_URL, SUPABASE_SECRET_KEY

# Create Supabase client
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SECRET_KEY
)


def upload_cargo_image(image_bytes, filename, mime_type):

    # Upload image to Supabase Storage
    response = supabase.storage.from_("cargo-images").upload(
        path=filename,
        file=image_bytes,
        file_options={
            "content-type": mime_type,
            "upsert": "true"
        }
    )

    return filename
def save_image_analysis(
    filename,
    storage_path,
    analysis
):
    response = supabase.table("image_analyses").insert({
        "filename": filename,
        "storage_path": storage_path,
        "damage_category": analysis["damage_category"],
        "severity_level": analysis["severity_level"],
        "prediction_confidence": analysis["prediction_confidence"],
        "inspection_recommendation": analysis["inspection_recommendation"]
    }).execute()

    return response.data

def save_risk_prediction(cargo_input, risk_level, risk_score, precautions):

    response = supabase.table("risk_predictions").insert({
        "cargo_input": cargo_input,
        "risk_level": risk_level,
        "risk_score": risk_score,
        "precautions": precautions
    }).execute()

    return response.data

# ==========================================
# FETCH PERMANENT INSPECTION HISTORY
# ==========================================

def get_image_history():
    response = (
        supabase
        .table("image_analyses")
        .select("*")
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )

    return response.data or []


def get_risk_history():
    response = (
        supabase
        .table("risk_predictions")
        .select("*")
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )

    return response.data or []
