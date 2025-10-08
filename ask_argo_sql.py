import os
import sys
import logging
import pandas as pd
from sqlalchemy import create_engine, text
import google.generativeai as genai

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# Now, you can use absolute imports from the project root
from config.settings import GOOGLE_API_KEY, DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, TABLE_NAME

# Configure logging to hide any other potential warnings
logging.getLogger('google.api_core.grpc_helpers').setLevel(logging.ERROR)

def get_ai_answer_sql(user_question: str, engine) -> tuple[str, str]:
    """
    Takes a simple question and orchestrates the Text-to-SQL process.
    
    This function is designed to be called by another script (e.g., the router).
    """
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    try:
        query = f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{TABLE_NAME}';"
        schema_df = pd.read_sql(query, engine)
        schema_str = "\n".join([f"- {row['column_name']} ({row['data_type']})" for _, row in schema_df.iterrows()])
    except Exception as e:
        error_msg = f"Error: Could not connect to the database or get schema. {e}"
        return error_msg, "Error occurred during schema retrieval"

    model = genai.GenerativeModel('models/gemini-pro-latest')
    prompt1 = f"""
    Given the table schema below, write ONLY a PostgreSQL query (no explanations) to answer the question.
    **Rules**: 
    1. Enclose all column and table names in double quotes
    2. Return ONLY the SQL query, nothing else
    3. Do not include the word 'postgresql' at the start of the query

    Schema for table "{TABLE_NAME}":
    {schema_str}

    Question: {user_question}

    SQL Query:
    """
    response1 = model.generate_content(prompt1)
    generated_sql = response1.text.strip().replace("```sql", "").replace("```", "")
    generated_sql = generated_sql.replace('"YOUR_TABLE_NAME"', f'"{TABLE_NAME}"')

    # --- Part 2: Execute Query and Summarize ---
    try:
        with engine.connect() as connection:
            result_df = pd.read_sql(text(generated_sql), connection)
    except Exception as e:
        error_msg = f"Error: The AI-generated SQL failed to execute. {e}"
        return error_msg, "Error occurred during SQL execution"

    prompt2 = f"""
    You are a helpful data analyst. Your job is to explain the results of a database query in a clear and friendly way.
    
    Original Question: "{user_question}"
    
    Query Result Data:
    {result_df.to_string()}
    
    Please provide a short, natural language summary of this result.
    """
    response2 = model.generate_content(prompt2)
    summary = response2.text.strip()
    
    # Return both the answer and context
    context = f"Generated SQL: {generated_sql}\n\nResults:\n{result_df.to_string()}"
    return summary, context
