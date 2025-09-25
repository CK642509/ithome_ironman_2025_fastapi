from google import genai
from google.genai import types

API_KEY = "your_api_key_here"

client = genai.Client(api_key=API_KEY)

response = client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents=["Explain how AI works"],
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_budget=0) # Disables thinking
    ),
)

for chunk in response:
    print(chunk.text, end="")