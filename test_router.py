"""
Test script for the query routing system.
"""

import os
import sys

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from scripts.stage2_rag.ask_argo_router import get_query_type
from scripts.stage2_rag.ask_argo_sql import get_ai_answer_sql
from scripts.stage2_rag.ask_argo_rag import get_ai_answer_rag
from sqlalchemy import create_engine
from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME
import logging

logging.basicConfig(level=logging.INFO)

def test_query_flow():
    # Setup database connection
    connection_string = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    # Test Case 1: Simple Query
    question1 = "What is the highest temperature recorded?"
    print("\n=== Test Case 1: Simple Query ===")
    print(f"Question: {question1}")
    type1 = get_query_type(question1)
    print(f"Classification: {type1}")
    if type1 == 'SIMPLE':
        response1 = get_ai_answer_sql(question1, engine)
    else:
        response1 = get_ai_answer_rag(question1, engine)
    print(f"Response: {response1}\n")
    
    # Test Case 2: Vague Query
    question2 = "Tell me about the temperature patterns in the Indian Ocean."
    print("=== Test Case 2: Vague Query ===")
    print(f"Question: {question2}")
    type2 = get_query_type(question2)
    print(f"Classification: {type2}")
    if type2 == 'SIMPLE':
        response2 = get_ai_answer_sql(question2, engine)
    else:
        response2 = get_ai_answer_rag(question2, engine)
    print(f"Response: {response2}")

if __name__ == "__main__":
    test_query_flow()