import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

api_key = os.getenv("HINDSIGHT_API_KEY")
base_url = os.getenv("HINDSIGHT_BASE_URL")

if not api_key or not base_url:
    raise RuntimeError("Check Hindsight details in .env")

print("Connecting to Hindsight...")

client = Hindsight(base_url=base_url, api_key=api_key)

try:
    client.create_bank(
        bank_id="smartcare-test",
        name="SmartCare AI Test"
    )
    print("Bank created!")

    client.retain(
        bank_id="smartcare-test",
        content="Customer prefers email support."
    )
    print("Memory stored successfully!")

    result = client.recall(
        bank_id="smartcare-test",
        query="How does the customer prefer support?"
    )

    print("Retrieved memories:")
    for item in result.results:
        print(item.text)

finally:
    client.close()