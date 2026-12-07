import json
import sqlite3

DB = "prices.db"
MAX_ROUNDS = 5


def get_ticket_price(destination_city: str) -> str:
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT price FROM prices WHERE city = ?", (destination_city.lower(),)).fetchone()
    return f"${row[0]:.0f}" if row else "No price data for this city"


# The only functions the model is allowed to ask for.
TOOL_FUNCTIONS = {"get_ticket_price": get_ticket_price}


def run_tool(tool_call):
    """Always returns a tool message, even when something goes wrong."""
    name = tool_call.function.name
    if name not in TOOL_FUNCTIONS:
        content = f"Error: there is no tool called {name}"
    else:
        try:
            arguments = json.loads(tool_call.function.arguments)
            content = str(TOOL_FUNCTIONS[name](**arguments))
        except (json.JSONDecodeError, TypeError) as e:
            content = f"Error: bad arguments: {e}"
        except Exception:
            content = "Error: the tool failed. Tell the user you could not look this up."
    return {"role": "tool", "tool_call_id": tool_call.id, "content": content}


def answer(client, model, messages, tools, **kwargs):
    messages = list(messages)
    for _ in range(MAX_ROUNDS):
        response = client.chat.completions.create(model=model, messages=messages, tools=tools, **kwargs)
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content
        messages.append(message)
        messages.extend(run_tool(call) for call in message.tool_calls)
    return "Sorry, I could not finish that. Please try asking in a simpler way."
