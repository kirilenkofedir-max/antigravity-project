import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load env variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment.")
    exit(1)

genai.configure(api_key=api_key)

print("Checking available models for your API key...")
try:
    with open("models.txt", "w", encoding="utf-8") as f:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                f.write(f"{m.name}\n")
                print(f"- {m.name}")
    print("Done. Wrote to models.txt")
except Exception as e:
    print(f"Error listing models: {e}")
