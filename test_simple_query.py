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

def test_simple_query():
    print("Testing simple query with Gemini Pro Latest...")
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro-latest",
            temperature=0.7,
            convert_system_message_to_human=True
        )
        response = llm.invoke("What is 2+2?")
        print("\nResponse from model:")
        print(response.content)
        return True
    except Exception as e:
        print(f"\nError: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_simple_query()
    if success:
        print("\n✅ Model connection test successful!")
    else:
        print("\n❌ Model connection test failed!")