from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
import argparse
from generate_content import generate_content

def main():
    parser = argparse.ArgumentParser(description="Chatbot", epilog="Please continue typing your prompt")
    parser.add_argument("user_prompt", type=str, help="User Prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("api key was not found")
    
    client = genai.Client(api_key=api_key) # init genai client
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])] # allows multiple text

    
    generate_content(client,messages,args)

if __name__ == "__main__":
    main()