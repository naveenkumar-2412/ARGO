import os
import sys
from langchain_google_genai import ChatGoogleGenerativeAI

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import GOOGLE_API_KEY

# Set up environment
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

def try_model(model_name):
    print(f"\nTesting model: {model_name}")
    print("-" * 50)
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.7,
            convert_system_message_to_human=True
        )
        response = llm.invoke("Hello!")
        print("✅ Model works!")
        print(f"Response: {response.content}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def main():
    print("Testing different Gemini model variations:")
    
    models_to_test = [
        "gemini-pro",
        "gemini-1.0-pro",
        "gemini-1.0-pro-latest",
        "gemini-pro-latest",
        "models/gemini-pro"
    ]
    
    for model in models_to_test:
        try_model(model)

if __name__ == "__main__":
    main()