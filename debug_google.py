import google.generativeai as genai
from src.config import settings
import os

def check_google():
    print("Direct Google AI Check")
    api_key = settings.GOOGLE_API_KEY.get_secret_value()
    genai.configure(api_key=api_key)
    
    print(f"API Key: {api_key[:5]}...{api_key[-5:]}")
    
    try:
        print("Listing models...")
        models = genai.list_models()
        flash_found = False
        for m in models:
            if '1.5-flash' in m.name:
                print(f"Found: {m.name}")
                flash_found = True
        
        if not flash_found:
            print("ERROR: gemini-1.5-flash not found!")
            
        print("Testing generation...")
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Hi")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"CRITICAL ERROR: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    check_google()
