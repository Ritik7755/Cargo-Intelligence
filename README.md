# Cargo ML service
    pip install -r requirements.txt
    python make_data.py      # risk_data.csv + images/ folders
    python train_risk.py
    # put 50+ photos in EACH images/<class>/ folder
    python train_image.py
    uvicorn app:app --port 8000   # test at http://localhost:8000/docs
