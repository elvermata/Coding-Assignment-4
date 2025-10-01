# structurer.py (Dog Breed Schema)
import openai
from openai import OpenAI
import os
import json
from datetime import datetime

# --- LLM Client Configuration 
endpoint = "https://cdong1--azure-proxy-web-app.modal.run"
api_key = "supersecretkey" 
deployment_name = "gpt-4o"

client = OpenAI(base_url=endpoint, api_key=api_key)

RAW_BLOB_PATH = "data/raw_blob.txt"
JSON_OUTPUT_PATH = "data/structured_data.json"
SOURCE_URL = "https://www.akc.org/dog-breeds/golden-retriever/" 

# --- NEW DOG BREED JSON SCHEMA ---
JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "description": "A unique, URL-safe identifier, e.g., 'golden-retriever'."},
        "breed_name": {"type": "string", "description": "The full name of the dog breed."},
        "group": {"type": "string", "description": "The AKC group (e.g., 'Sporting Group')."},
        "temperament": {"type": "string", "description": "Three to five key words describing the breed's personality."},
        "life_expectancy": {"type": "string", "description": "The expected lifespan (e.g., '10-12 years')."},
        "size": {"type": "string", "description": "The size classification and weight range (e.g., 'Medium; 50-80 pounds')."},
        "hypoallergenic": {"type": "boolean", "description": "True if hypoallergenic, false otherwise."},
        "source_url": {"type": "string", "description": "The original AKC URL."},
        "extracted_at": {"type": "string", "format": "date-time", "description": "The current timestamp in ISO 8601 format."}
    },
    "required": ["id", "breed_name", "group", "temperament", "life_expectancy", "size", "hypoallergenic", "source_url", "extracted_at"]
}

def structure_data_with_llm():
    if not os.path.exists(RAW_BLOB_PATH):
        print(f"❌ Error: Raw blob file not found at {RAW_BLOB_PATH}. Run collector.py first.")
        return

    with open(RAW_BLOB_PATH, "r", encoding="utf-8") as f:
        raw_text = f.read()

    current_timestamp = datetime.now().isoformat()
    unique_id = SOURCE_URL.split('/')[-2] # Uses 'golden-retriever'

    prompt_content = f"""
    You are an expert dog breed data structurer. Analyze the provided dog breed text and extract key information into a **valid JSON object**.

    **INSTRUCTIONS:**
    1. **DO NOT** include any text outside of the JSON object.
    2. The JSON output **MUST** strictly adhere to the schema below.
    3. For the 'id' field, use: {unique_id}
    4. For 'extracted_at', use: {current_timestamp}

    **JSON Schema:** {json.dumps(JSON_SCHEMA)}

    **RAW TEXT TO BE PROCESSED:**
    ---
    {raw_text}
    ---
    """

    print("Calling LLM to structure breed data...")
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are an expert JSON data structurer. Return ONLY the JSON object."},
            {"role": "user", "content": prompt_content}
        ]
    )

    json_string = response.choices[0].message.content.strip()

    try:
        json_string = json_string.strip('```json').strip('```')
        structured_data = json.loads(json_string)
        
        with open(JSON_OUTPUT_PATH, "w", encoding="utf-8") as f:
            json.dump(structured_data, f, indent=4)
        
        print(f"✅ Successfully structured and saved JSON to {JSON_OUTPUT_PATH}")

    except json.JSONDecodeError as e:
        print(f"❌ ERROR: LLM did not return valid JSON. Error: {e}")

if __name__ == "__main__":
    structure_data_with_llm()