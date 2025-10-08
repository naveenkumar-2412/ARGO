import os
import sys
import google.generativeai as genai

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import GOOGLE_API_KEY

def test_api_key():
    print("Testing Google API Key...")
    print(f"API Key (first 10 chars): {GOOGLE_API_KEY[:10]}...")
    
    try:
        # Configure the API
        genai.configure(api_key=GOOGLE_API_KEY)
        
        # Try to create a model (this will validate the API key)
        model = genai.GenerativeModel('gemini-flash-latest')
        
        # Try a simple generation
        response = model.generate_content("Say 'API key is working!'")
        print("\nAPI Response:", response.text)
        print("\n✅ API key is valid and working!")
        return True
        
    except Exception as e:
        print("\n❌ Error testing API key:", str(e))
        return False

if __name__ == "__main__":
    test_api_key()