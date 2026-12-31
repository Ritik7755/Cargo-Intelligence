from supabase import create_client
from config import SUPABASE_URL, SUPABASE_SECRET_KEY

if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
    raise ValueError("Supabase credentials are missing from backend/.env")

try:
    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_SECRET_KEY
    )

    buckets = supabase.storage.list_buckets()

    print("Supabase connection successful!")
    print("Available storage buckets:")

    for bucket in buckets:
        print("-", bucket.name)

except Exception as e:
    print("Supabase connection failed!")
    print("Error:", e)