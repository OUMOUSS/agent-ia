import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

reponse = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Réponds juste : OK",
)
print("[OK] Gemini répond :", reponse.text)
