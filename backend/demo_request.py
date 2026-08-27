import requests
import json
import time

API_URL = "http://localhost:8001"

print("--- AI RESEARCHER DEMO ---")
print("1. Uploading document to Vector Database...")
upload_data = {
    "text": "The company refund policy dictates that all refunds must be requested within 30 days of purchase and include the original receipt."
}
response = requests.post(f"{API_URL}/upload", json=upload_data)
print(f"Status: {response.json()['status']}\n")
time.sleep(1)

print("2. Sending user question to the Orchestrator...")
query_data = {
    "question": "What is the refund policy?"
}
print(f"User: {query_data['question']}\n")
time.sleep(1)

print("3. Orchestrator executing retrieval and context generation...")
response = requests.post(f"{API_URL}/ask", json=query_data)
time.sleep(1)

print("4. JSON Response received from AI Backend:")
print(json.dumps(response.json(), indent=2))
