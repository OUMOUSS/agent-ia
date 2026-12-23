import os
from dotenv import load_dotenv
from mistralai.client import Mistral

load_dotenv()

with Mistral(api_key=os.getenv("MISTRAL_API_KEY")) as client:
    reponse = client.chat.complete(
        model="mistral-small-latest",
        messages=[{"role": "user", "content": "Réponds juste : OK"}],
    )
    print("[OK] Mistral répond :", reponse.choices[0].message.content)
