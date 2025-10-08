import os
import sys
from sqlalchemy import create_engine

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME
from scripts.stage2_rag.ask_argo_router import get_query_type
from scripts.stage2_rag.ask_argo_rag import get_ai_answer_rag

def test_rag(max_retries=5, retry_delay=30):
    # Create database engine
    engine = create_engine(f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
    
    # Test question
    question = "What patterns can you observe in the temperature variations across different depths?"
    
    for attempt in range(max_retries):
        try:
            # Get query type
            query_type = get_query_type(question)
            print(f"Query classified as: {query_type}")
            
            if query_type == 'VAGUE':
                # Use RAG for complex questions
                answer, context = get_ai_answer_rag(question, engine)
                print("\nAnswer:")
                print(answer)
                print("\nContext used:")
                print(context)
                break
            else:
                print("Query was classified as SIMPLE - would use SQL instead")
                break
        
        except Exception as e:
            if "quota" in str(e).lower() and attempt < max_retries - 1:
                print(f"\nAPI quota exceeded. Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})")
                import time
                time.sleep(retry_delay)
            else:
                print(f"\nError: {str(e)}")
                break

if __name__ == "__main__":
    test_rag()