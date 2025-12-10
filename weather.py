import os
import requests
import json
import boto3
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
BUCKET = os.getenv("AWS_S3_BUCKET")

s3 = boto3.client("s3")

CITIES = ["London", "New York", "Mumbai", "Tokyo", "Sydney"]

def fetch_weather(city):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=imperial"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        return {
            "city": city,
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"],
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {"city": city, "error": str(e)}

def upload_to_s3(content):
    filename = f"weather_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    s3.put_object(
        Bucket=BUCKET,
        Key=filename,
        Body=json.dumps(content),
        ContentType="application/json"
    )
    print(f"Uploaded to S3 => {filename}")

def main():
    results = []
    for city in CITIES:
        print(f"Fetching weather for {city}...")
        results.append(fetch_weather(city))

    upload_to_s3(results)
    print("Completed successfully!")

if __name__ == "__main__":
    main()
