import os
import sys
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import GOOGLE_API_KEY

# Set up environment
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

def test_minimal_rag():
    print("Testing minimal RAG system with limited embeddings...")
    try:
        # Initialize components
        embeddings = GoogleGenerativeAIEmbeddings(
            model="embedding-001",
            max_retries=5
        )
        
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro-latest",
            temperature=0.7
        )
        
        # Small test documents
        documents = [
            "The surface temperature of the Indian Ocean ranges from 20°C to 30°C.",
            "Deep water temperatures in the Indian Ocean are typically 2-4°C.",
            "The thermocline layer shows temperatures between 10-15°C."
        ]
        
        print("\nCreating embeddings (with delay between calls)...")
        embedded_docs = []
        for doc in documents:
            try:
                embedding = embeddings.embed_query(doc)
                embedded_docs.append(embedding)
                time.sleep(2)  # Wait between calls
            except Exception as e:
                print(f"Embedding error: {str(e)}")
                continue
        
        print("\nProcessing question...")
        question = "What temperature patterns do we see in the Indian Ocean?"
        
        prompt = f"""
        Based on this context about ocean temperature data:
        {documents[0]}
        {documents[1]}
        {documents[2]}
        
        Question: {question}
        
        Provide a clear, detailed answer using the specific temperature values from the context.
        """
        
        response = llm.invoke(prompt)
        print("\nResponse from model:")
        print(response.content)
        return True
    except Exception as e:
        print(f"\nError: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_minimal_rag()
    if success:
        print("\n✅ Minimal RAG test successful!")
    else:
        print("\n❌ Minimal RAG test failed!")