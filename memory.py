
import os
import asyncio
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

def get_bank_id(customer_id):
    safe_id = "".join(
        c for c in customer_id if c.isalnum() or c in "_-"
    )
    return f"smartcare-{safe_id}"


async def run_memory_operation(operation):
    client = Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL"),
        api_key=os.getenv("HINDSIGHT_API_KEY")
    )

    try:
        return await operation(client)
    finally:
        await client.aclose()


def run_async(operation):
    return asyncio.run(run_memory_operation(operation))


def setup_memory(customer_id):
    async def operation(client):
        bank_id = get_bank_id(customer_id)

        try:
            await client.acreate_bank(
                bank_id=bank_id,
                name=f"SmartCare Customer {customer_id}"
            )
            print("Customer memory bank ready!")
        except Exception as e:
            print("Bank setup:", e)

    run_async(operation)


def save_memory(customer_id, message):
    async def operation(client):
        await client.aretain(
            bank_id=get_bank_id(customer_id),
            content=message
        )

    run_async(operation)

    run_async(operation)


def get_memory(customer_id, query):
    async def operation(client):
        result = await client.arecall(
            bank_id=get_bank_id(customer_id),
            query=query
        )
        return [item.text for item in result.results]

    return run_async(operation)
