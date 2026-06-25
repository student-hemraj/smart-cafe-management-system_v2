from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)

def get_response(message):

    prompt = f"""
    You are Smart Cafe AI Assistant.

    Rules:
    - Only answer questions related to Smart Cafe.
    - Help customers with menu information.
    - Help with table booking.
    - Tell cafe timings.
    - Recommend food and drinks.
    - Do not answer unrelated topics.

    Customer: {message}
    """

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are Smart Cafe AI Assistant."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile"
        )

        return chat_completion.choices[0].message.content

    except Exception as e:
        return f"Bot Connection Error: {e}"