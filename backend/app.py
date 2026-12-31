

from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from uuid import uuid4
import io

import joblib
import pandas as pd

from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel, Field
from PIL import Image

from gemini_service import analyze_cargo_image

from supabase_service import (
    upload_cargo_image,
    save_image_analysis,
    save_risk_prediction,
    get_image_history,
    get_risk_history
)

# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "risk_model.pkl"


# ==========================================
# FASTAPI APPLICATION
# ==========================================


app = FastAPI(
    title="Cargo Intelligence API",
    description="Cargo damage analysis and risk prediction",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://cargo-intelligence-frontend.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# LOAD EXISTING RANDOM FOREST MODEL
# ==========================================

try:
    risk_model = joblib.load(MODEL_PATH)
    print("Risk prediction model loaded successfully.")

except Exception as e:
    raise RuntimeError(f"Could not load risk model: {e}")


# ==========================================
# HOME / HEALTH CHECK
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Cargo Intelligence API is running",
        "status": "success"
    }


# ==========================================
# IMAGE DAMAGE ANALYSIS
# GEMINI + SUPABASE STORAGE + DATABASE
# ==========================================

@app.post("/analyze")
async def analyze(file: UploadFile):

    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG or WEBP image."
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image size must be below 10 MB."
        )

    try:

        # STEP 1: Verify uploaded image

        with Image.open(io.BytesIO(image_bytes)) as image:
            image.verify()


        # STEP 2: Generate unique storage filename

        extension = {
            "image/jpeg": ".jpeg",
            "image/png": ".png",
            "image/webp": ".webp"
        }[file.content_type]

        storage_path = f"cargo-uploads/{uuid4()}{extension}"


        # STEP 3: Upload image to Supabase Storage

        upload_cargo_image(
            image_bytes=image_bytes,
            filename=storage_path,
            mime_type=file.content_type
        )


        # STEP 4: Analyse image using Gemini

        result = analyze_cargo_image(
            image_bytes=image_bytes,
            mime_type=file.content_type
        )


        # STEP 5: Save analysis in Supabase PostgreSQL

        database_result = save_image_analysis(
            filename=file.filename or "uploaded_image",
            storage_path=storage_path,
            analysis=result
        )


        # STEP 6: Return complete response

        return {
            "status": "success",
            "message": "Image analysed and saved successfully.",
            "filename": file.filename,
            "storage_path": storage_path,
            "damage_analysis": result,
            "database_saved": bool(database_result)
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Image processing failed: {str(e)}"
        )


# ==========================================
# CARGO RISK PREDICTION MODEL
# ==========================================

class Cargo(BaseModel):

    category: str

    weight_kg: float = Field(gt=0)

    volume_m3: float = Field(gt=0)

    packaging: str

    distance_km: float = Field(gt=0)

    handling: str

    previous_damages: int = Field(ge=0)

    storage: str


# ==========================================
# PREDICT RISK + SAVE TO SUPABASE
# ==========================================

@app.post("/predict-risk")
def predict(cargo: Cargo):

    try:

        # STEP 1: Convert input into DataFrame

        cargo_data = pd.DataFrame([
            cargo.model_dump()
        ])


        # STEP 2: Predict risk probabilities

        probabilities = risk_model.predict_proba(
            cargo_data
        )[0]


        # STEP 3: Create probability mapping

        probability_map = dict(
            zip(risk_model.classes_, probabilities)
        )


        # STEP 4: Identify highest probability risk

        risk_level = max(
            probability_map,
            key=probability_map.get
        )


        # STEP 5: Calculate risk score

        risk_score = round(
            float(
                probability_map.get("Medium", 0) * 50
                + probability_map.get("High", 0) * 100
            )
        )


        # STEP 6: Generate precautions

        precautions = {

            "Low": [
                "Standard handling"
            ],

            "Medium": [
                "Add padding",
                "Limit stacking"
            ],

            "High": [
                "Fragile handling procedure",
                "Manual inspection before dispatch"
            ]
        }

        selected_precautions = precautions.get(
            risk_level,
            []
        )


        # STEP 7: Save prediction in Supabase

        database_result = save_risk_prediction(
            cargo_input=cargo.model_dump(),
            risk_level=risk_level,
            risk_score=risk_score,
            precautions=selected_precautions
        )


        # STEP 8: Return prediction response

        return {

            "status": "success",

            "risk_level": risk_level,

            "risk_score": risk_score,

            "precautions": selected_precautions,

            "database_saved": bool(database_result)
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Risk prediction failed: {str(e)}"
        )

# ==========================================
# PERMANENT IMAGE INSPECTION HISTORY
# ==========================================

@app.get("/history/images")
def image_history():

    try:
        records = get_image_history()

        return {
            "status": "success",
            "total": len(records),
            "records": records
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch image history: {str(e)}"
        )


# ==========================================
# PERMANENT CARGO RISK HISTORY
# ==========================================

@app.get("/history/risks")
def risk_history():

    try:
        records = get_risk_history()

        return {
            "status": "success",
            "total": len(records),
            "records": records
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch risk history: {str(e)}"
        )
