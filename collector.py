# collector.py - FINAL VERSION FOR DOG TIME (GENERIC TEXT EXTRACTION)
import requests
from bs4 import BeautifulSoup
import os

# --- Configuration ---
# Targeting the Dog Time page for the Golden Retriever
URL = "https://dogtime.com/dog-breeds/golden-retriever"
OUTPUT_DIR = "data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_blob.txt")

HEADERS = {
    # Standard header to mimic a browser
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Ensure the 'data' directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

def scrape_breed_data(url):
    """
    Fetches the Dog Time HTML and extracts all readable text content 
    using a highly generic method to ensure success.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status() 
        print(f"✅ Successfully fetched URL (Status: {response.status_code}). Parsing content...")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        page_text = []

        # Target general tags that contain readable text
        # This is robust because it doesn't rely on specific, changing CSS classes
        all_tags = soup.find_all(['h1', 'h2', 'p', 'li', 'dt', 'dd'])
        
        for tag in all_tags:
            text = tag.get_text(strip=True)
            
            # Filter out short, junk text and site navigation elements
            if len(text) > 20 and not text.startswith(('Skip to', 'Close', 'Follow us', 'Read Next')): 
                page_text.append(text)

        if not page_text:
             print("⚠️ Warning: Could not extract any substantial text from the fetched HTML.")
             return None 

        print(f"✅ Extracted {len(page_text)} content snippets.")
        # Return the large text blob for the LLM to process
        return '\n\n'.join(page_text)

    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: A connection/request problem occurred: {e}")
        return None

# --- Execution ---
if __name__ == "__main__":
    raw_blob_content = scrape_breed_data(URL) 
    if raw_blob_content:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(raw_blob_content)
        print(f"✅ Successfully saved raw blob to {OUTPUT_FILE}")
    else:
        # This will only print if the function returns None
        print("❌ Failed to create raw_blob.txt")