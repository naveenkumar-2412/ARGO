"""
Test script to list available Google AI models.
"""

import os
import sys
import google.generativeai as genai

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Add the project root to the Python path
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import GOOGLE_API_KEY

def list_models():
    genai.configure(api_key=GOOGLE_API_KEY)
    
    print("Available Google AI Models:")
    for m in genai.list_models():
        print(f"- {m.name}")
        print(f"  Supported generation methods: {m.supported_generation_methods}")
        print()

if __name__ == "__main__":
    list_models()