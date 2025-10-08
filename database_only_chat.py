"""
Simple chat module that only uses the database (no RAG).
This is used as a fallback when vector search is not needed.
"""

import os
import sys
from sqlalchemy import create_engine
from typing import Optional

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME
from scripts.stage2_rag.ask_argo_sql import get_ai_answer_sql

def get_database_only_answer(question: str) -> Optional[str]:
    """
    Get a response using only the database (no vector search).
    
    Args:
        question (str): User's question
        
    Returns:
        Optional[str]: Response from the database query, or None if error
    """
    try:
        # Create database connection
        connection_string = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        engine = create_engine(connection_string)
        
        # Get response using SQL-based approach
        response = get_ai_answer_sql(question, engine)
        return response
        
    except Exception as e:
        print(f"Error in database chat: {str(e)}")
        return None