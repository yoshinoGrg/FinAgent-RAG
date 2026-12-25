import json
import requests

URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"


# Simulated transaction database
def get_transaction(transaction_id):

    if transaction_id == "TX102":

        return {
            "transaction_id": "TX102",
            "amount": 2499,
            "currency": "INR",
            "status": "ON_HOLD",
            "reason": "Verification pending"
        }

    return {"error": "Transaction not found"}


# Tool definition exposed to the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_transaction",
            "description": (
                "Retrieve transaction details by ID"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "transaction_id": {
                        "type": "string",
                        "description": "Transaction ID"
                    }
                },
                "required": ["transaction_id"]
            }
        }
    }
]


messages = [
    {
        "role": "system",
        "content": (
            "You are a payment support assistant. "
            "Use the available tool to retrieve "
            "transaction details. Do not invent data."
        )
    },
    {
        "role": "user",
        "content": "What is the status of transaction TX102?"
    }
]


def chat(messages):

    response = requests.post(
        URL,
        json={
            "model": MODEL,
            "messages": messages,
            "tools": tools,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_ctx": 4096
            }
        },
        timeout=120
    )

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()["message"]


# Step 1: Ask the model to select a tool
result = chat(messages)

print("\nMODEL RESPONSE:")
print(json.dumps(result, indent=2))


# Step 2: Identify requested tools
tool_calls = result.get("tool_calls", [])

if not tool_calls:

    print("\nNo native tool call detected.")
    raise SystemExit(1)


messages.append(result)


# Step 3: Execute allowed tools
for call in tool_calls:

    function = call["function"]

    name = function["name"]
    arguments = function["arguments"]

    if isinstance(arguments, str):
        arguments = json.loads(arguments)

    if name != "get_transaction":
        raise ValueError("Unknown tool requested")

    transaction_id = arguments["transaction_id"]

    print("\nTOOL SELECTED:", name)
    print("ARGUMENTS:", arguments)

    tool_result = get_transaction(transaction_id)

    print("\nTOOL RESULT:")
    print(json.dumps(tool_result, indent=2))

    messages.append({
        "role": "tool",
        "tool_name": name,
        "content": json.dumps(tool_result)
    })


# Step 4: Generate grounded final answer
final_answer = chat(messages)

print("\nFINAL AI ANSWER:")
print(final_answer["content"])
