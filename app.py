import requests
import streamlit as st

api_key = st.secrets["GROQ_API_KEY"].strip()

url = "https://api.groq.com/openai/v1/models"

headers = {
    "Authorization": f"Bearer {api_key}"
}

response = requests.get(url, headers=headers)

print("Status:", response.status_code)

if response.status_code == 200:
    print("SUCCESS: Groq API authentication working!")
    print("Available models:", [
        model["id"] for model in response.json()["data"]
    ])
else:
    print("Authentication failed:", response.text)
