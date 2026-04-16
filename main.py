from fastapi import FastAPI, UploadFile, File, HTTPException
from google import genai
from PIL import Image
from dotenv import load_dotenv
import io
import json
import os

load_dotenv()

# 1. Initialize the App
app = FastAPI()

# 2. Configure the Modern Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@app.get("/")
def health_check():
    return {"status": "Volt Vision API is online ⚡"}

@app.post("/scan")
async def scan_meal(file: UploadFile = File(...)):
    try:
        # Read the image sent from Android
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # The Prompt
        prompt = """
        You are a master nutritionist. Analyze the image and estimate the nutritional value.
        You MUST return ONLY a valid JSON object matching this exact structure:
        {
            "food_name": "Name of the meal",
            "calories": 0,
            "protein": 0,
            "carbs": 0,
            "fat": 0
        }
        Do not use markdown formatting like ```json. Just return the raw JSON text.
        """

       # Call the new Gemini API
        response = client.models.generate_content(
            model='gemini-2.5-flash',  # <--- CHANGE THIS FROM 1.5 to 2.5
            contents=[prompt, image],
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )

        # Parse and return to Android
        meal_data = json.loads(response.text)
        return meal_data

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to process image")