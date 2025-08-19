import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Get the API key from environment variables
api_key = os.getenv("gemini_api_key")

# Set up Gemini API (replace with your key)
genai.configure(api_key=api_key)

# Initialize the model (1.5 flash is fast and efficiew
with open("bot/instruction.txt","r") as f:
    instruction = f.read()
    
    model = genai.GenerativeModel("gemini-1.5-flash",system_instruction=instruction)

def query(query):
    """
    Generate a response from the Gemini model based on the provided prompt.
    """
    # Generate a response using the model
    response = model.generate_content(query)

    return response.text 