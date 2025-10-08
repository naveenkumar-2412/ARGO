import os
import sys
import google.generativeai as genai

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import GOOGLE_API_KEY

# Configure the API key
genai.configure(api_key=GOOGLE_API_KEY)

def main():
    print("Available Gemini Models:")
    print("-" * 50)
    try:
        models = genai.list_models()
        for model in models:
            if "gemini" in model.name.lower():
                print(f"Model Name: {model.name}")
                print(f"Display Name: {model.display_name}")
                print(f"Description: {model.description}")
                print(f"Supported Generation Methods: {model.supported_generation_methods}")
                print("-" * 50)
    except Exception as e:
        print(f"Error listing models: {str(e)}")

if __name__ == "__main__":
    main()