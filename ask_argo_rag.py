import os
import sys
import logging
from typing import List
import pandas as pd
from sqlalchemy import create_engine, text
from scripts.stage2_rag.embedding_cache import EmbeddingCache
from scripts.stage2_rag.rate_limiter import rate_limit
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

# Now, you can use absolute imports from the project root
from config.settings import GOOGLE_API_KEY, DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, TABLE_NAME

# Temporarily hide the startup warning from the Google API client
stderr_original = sys.stderr
sys.stderr = open(os.devnull, 'w')
try:
    import chromadb
finally:
    sys.stderr = stderr_original

# Configure logging to hide any other potential warnings
logging.getLogger('google.api_core.grpc_helpers').setLevel(logging.ERROR)

# Set up Google API key
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# Verify API key is set
if not os.environ.get("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY environment variable is not set")

# Configure Google API with the key explicitly
import google.generativeai as genai
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize Langchain components
try:
    # Initialize embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="embedding-001",
        max_retries=5
    )
    
    # Initialize vector store
    db_path = os.path.join(project_root, "vector_db")
    vectorstore = Chroma(persist_directory=db_path, embedding_function=embeddings)

    # Initialize LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-pro-latest",
        temperature=0.7,
        convert_system_message_to_human=True
    )
except Exception as e:
    logging.error(f"Error initializing AI components: {e}")
    raise

# Define the RAG prompt template
template = """
You are an expert in oceanographic data analysis. Using the provided context and your knowledge,
provide a detailed answer to the user's question. If specific data points are mentioned in the context,
include them in your response.

Context from the database:
{context}

User's Question: {question}

Provide a clear, concise answer that directly addresses the question while incorporating relevant
information from the context. If the context doesn't contain enough information to fully answer
the question, acknowledge this and suggest what additional information might be helpful.
"""

prompt = ChatPromptTemplate.from_template(template)

@rate_limit
def get_ai_answer_rag(user_question: str, engine) -> tuple[str, str]:
    """
    Takes a user's question, uses RAG to find context, then orchestrates
    the response generation using RAG.
    
    This function is designed to be called by another script (e.g., the router).
    
    Returns:
        tuple[str, str]: A tuple containing (answer, context)
    """
    try:
        # Step 1: Get documents from the vector store
        docs = vectorstore.similarity_search(user_question, k=3)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Step 2: Generate response using the LLM
        prompt_args = {
            "context": context,
            "question": user_question
        }
        
        # Create and invoke the chain
        chain = prompt | llm
        response = chain.invoke(prompt_args)
        
        # Extract the response text
        answer = response.content if hasattr(response, 'content') else str(response)
        
        logging.info("Generated RAG response successfully")
        return answer, context
        
    except Exception as e:
        error_msg = str(e)
        logging.error(f"Error in RAG process: {error_msg}")
        return (f"AI service temporarily unavailable. Please try again in a few minutes. Error: {error_msg}",
                "Error retrieving context")


def search_and_answer_argo(user_question: str):
    """
    Wrapper function for Streamlit compatibility
    Returns (answer, context) tuple
    """
    answer = ""
    context = ""
    try:
        # Create database engine
        from sqlalchemy import create_engine
        engine = create_engine(f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
        
        # Get AI answer using RAG
        answer = get_ai_answer_rag(user_question, engine)
        
        # Get context from vector database
        documents = vectorstore.similarity_search(user_question, k=3)
        context = "\n".join([f"Float: {doc.metadata.get('platform_number', 'unknown')} from file: {doc.metadata.get('source_file', 'unknown')}. Parameters: {doc.page_content}" for doc in documents])
        
    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower() or "rate" in str(e).lower():
            answer = "🚫 Google AI API rate limit exceeded. The free tier has a very low limit. Please wait a few minutes and try again, or consider upgrading your API quota."
        else:
            answer = f"AI system error: {str(e)}. Please try again later."
        context = f"Vector database context unavailable: {str(e)}"
    
    return answer, context
