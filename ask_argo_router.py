import os
import sys
import logging
import google.generativeai as genai
from sqlalchemy import create_engine
from scripts.stage2_rag.rate_limiter import rate_limit

# Configure logging
logging.basicConfig(level=logging.INFO)

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# Now, you can use absolute imports from the project root
from config.settings import GOOGLE_API_KEY, DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME
# Import the functions from the other models
from scripts.stage2_rag.ask_argo_sql import get_ai_answer_sql
from scripts.stage2_rag.ask_argo_rag import get_ai_answer_rag


@rate_limit
def get_query_type(user_question: str) -> str:
    """
    Classifies a user's question as either 'SIMPLE' or 'VAGUE' using an LLM.
    
    Args:
        user_question (str): The question to classify.
        
    Returns:
        str: 'SIMPLE' or 'VAGUE'. Defaults to 'VAGUE' if an unexpected
             classification is returned or if there's an error.
    """
    try:
        genai.configure(api_key=GOOGLE_API_KEY)
        # Configure with retry settings
        genai.configure(
            api_key=GOOGLE_API_KEY,
            transport="rest",  # More stable for rate limits
            timeout=60  # Longer timeout
        )
        model = genai.GenerativeModel('gemini-pro-latest')
        logging.info(f"Classifying question: {user_question}")

        prompt = f"""
        You are a query classifier. Your task is to analyze a user's question about a database
        and determine if it can be answered with a simple, direct SQL query or if it is vague
        and requires more context (like time, location, or specific values).
        
        If the question is direct (e.g., 'What is the maximum temperature?'), return 'SIMPLE'.
        If the question is vague (e.g., 'Is the temperature high?'), return 'VAGUE'.
        
        Respond with only one word: 'SIMPLE' or 'VAGUE'.
        
        Question: {user_question}
        
        Classification:
        """
        
        response = model.generate_content(prompt)
        classification = response.text.strip().upper()
        
        if classification not in ['SIMPLE', 'VAGUE']:
            logging.warning(f"Unexpected classification '{classification}', defaulting to VAGUE")
            return 'VAGUE'
        
        logging.info(f"Question classified as: {classification}")
        return classification
        
    except Exception as e:
        logging.error(f"Error classifying question: {str(e)}")
        return 'VAGUE'

    return classification

def main():
    """
    Main function to handle user interaction and route the query.
    """
    if "YOUR_GOOGLE_API_KEY" in GOOGLE_API_KEY:
        print("❌ ERROR: Please configure your Google AI API key in the settings.py file.")
        return
        
    genai.configure(api_key=GOOGLE_API_KEY)
    db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    db_engine = create_engine(db_url)
    
    print("Welcome to the Argo Data Explorer! Type 'exit' or 'quit' to end the session.")
    
    while True:
        question = input("\nAsk a question about the Argo data: ")
        
        if question.lower() in ['exit', 'quit']:
            print("Thank you for using the Argo Data Explorer. Goodbye!")
            break
        
        if question:
            # Route the query
            query_type = get_query_type(question)
            print(f"\nRouter classified query as: {query_type}")

            # Call the appropriate model based on the classification
            if query_type == 'SIMPLE':
                final_answer, context = get_ai_answer_sql(question, db_engine)
            else:
                final_answer, context = get_ai_answer_rag(question, db_engine)
            
            # Display the final answer from the chosen model
            print("\n--- Answer ---")
            print(final_answer)
            print("\n--- Context ---")
            print(context)
        else:
            print("No question asked.")

if __name__ == "__main__":
    main()
