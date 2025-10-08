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

def test_rag_query():
    print("Testing RAG query with limited context...")
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro-latest",
            temperature=0.7
        )
        
        # Simplified context
        context = """
        The Argo float data shows temperature variations across different depths.
        At the surface (0-10m), temperatures range from 20°C to 30°C.
        In the middle layers (100-500m), temperatures decrease to 10-15°C.
        In deep waters (>1000m), temperatures are typically 2-4°C.
        """
        
        prompt = f"""
        Based on this context about ocean temperature data:
        {context}
        
        Question: What temperature patterns do we see across different depths?
        """
        
        response = llm.invoke(prompt)
        print("\nResponse from model:")
        print(response.content)
        return True
    except Exception as e:
        print(f"\nError: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_rag_query()
    if success:
        print("\n✅ RAG query test successful!")
    else:
        print("\n❌ RAG query test failed!")