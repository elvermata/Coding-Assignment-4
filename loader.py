# loader.py - Pushes structured data to Supabase
import os
import json
from supabase import create_client, Client

# --- Configuration ---
# Supabase credentials are read from environment variables
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# File paths
JSON_INPUT_PATH = "data/structured_data.json"
TABLE_NAME = "structured_content"

def load_data_to_supabase():
    """Reads structured JSON and upserts it to the Supabase table."""
    
    # 1. Check Credentials
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("❌ ERROR: Supabase credentials not found.")
        print("Please set SUPABASE_URL and SUPABASE_KEY environment variables.")
        return

    # 2. Check JSON File
    if not os.path.exists(JSON_INPUT_PATH):
        print(f"❌ ERROR: Structured data file not found at {JSON_INPUT_PATH}. Run structurer.py first.")
        return

    with open(JSON_INPUT_PATH, 'r', encoding='utf-8') as f:
        # Load the single dog breed object from the JSON file
        data_to_load = json.load(f)

    # 3. Connect to Supabase
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print(f"❌ ERROR: Could not connect to Supabase: {e}")
        return

    # 4. Upsert Data
    try:
        # Supabase expects a list of dictionaries for bulk operations, so we wrap the single object.
        response = supabase.table(TABLE_NAME).upsert([data_to_load]).execute()

        # Check for database errors
        if response.data is None or 'error' in response.data:
             print(f"❌ ERROR during upsert: {response.data.get('error', 'Unknown database error')}")
             return

        print(f"✅ Data successfully upserted to Supabase table: {TABLE_NAME}")
        print(f"Data ID: {data_to_load.get('id')}")

    except Exception as e:
        print(f"❌ ERROR during upsert operation: {e}")

if __name__ == "__main__":
    load_data_to_supabase()