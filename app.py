import os
import requests
from openai import AzureOpenAI
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from datetime import datetime
import pytz

# --- Load environment variables ---
load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")
weather_api_key = os.getenv("OPENWEATHER_API_KEY")

# --- Initialize Azure OpenAI Client ---
client = AzureOpenAI(
    api_version=api_version,
    azure_endpoint=endpoint,
    api_key=api_key,
)

# --- Function: get current local date/time ---
def get_local_datetime(timezone_str="Africa/Nairobi"):
    tz = pytz.timezone(timezone_str)
    now = datetime.now(tz)
    formatted = now.strftime("%A, %d %B %Y, %I:%M:%S %p")
    return formatted

# --- Function: get current weather ---
def get_weather(city="Nairobi", country="KE"):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city},{country}&appid={weather_api_key}&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        if data.get("main"):
            temp = data["main"]["temp"]
            description = data["weather"][0]["description"].capitalize()
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]
            return f"{description}, {temp}°C, Humidity: {humidity}%, Wind: {wind_speed} m/s"
        else:
            return "Weather data unavailable."
    except Exception as e:
        return f"Error fetching weather: {e}"

# --- Function: read text from docs folder ---
def read_documents(folder="docs"):
    text_data = []
    for file in os.listdir(folder):
        path = os.path.join(folder, file)
        if file.endswith(".txt"):
            with open(path, "r", encoding="utf-8") as f:
                text_data.append(f.read())
        elif file.endswith(".pdf"):
            reader = PdfReader(path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            text_data.append(text)
    return "\n".join(text_data)

# --- Context prep ---
docs_context = read_documents("docs")
current_datetime = get_local_datetime()
weather_info = get_weather("Nairobi", "KE")

# --- Example user question ---
question = "summarize the documents it has for hackathon?"

# --- Build prompt ---
prompt = f"""
You are a helpful assistant that uses live information.

Current local date/time: {current_datetime}
Current weather: {weather_info}

Use the following document context if relevant:
{docs_context[:8000]}

Question: {question}
"""

# --- Send to Azure OpenAI ---
response = client.chat.completions.create(
    model=deployment,
    messages=[
        {"role": "system", "content": "You are an intelligent assistant that combines live weather, time, and document data."},
        {"role": "user", "content": prompt}
    ],
    temperature=0.6,
    max_tokens=1000
)

# --- Output ---
print("\n📅 Local Date & Time:", current_datetime)
print("🌤️ Weather:", weather_info)
print("\n💬 Assistant Response:\n", response.choices[0].message.content)
