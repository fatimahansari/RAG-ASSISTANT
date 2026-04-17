import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env in this file directly
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

print("Key loaded?", GEMINI_API_KEY is not None)

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.0-flash")

response = model.generate_content("Say hi in one short sentence.")
print(response.text)iu