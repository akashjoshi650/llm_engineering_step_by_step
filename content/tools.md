::: learn
- What tool calling is, and who really runs the code
- How to describe a function so the model can use it
- The full tool loop, message by message, in a live demo
- How to connect a database safely
- Three crashes hiding in the course code
:::

*Course: Week 2 Day 4. This is the most important lesson of the first two weeks.*

## 1. The idea

Ask FlightAI *"How much is a ticket to London?"* and it can only guess. A **tool** is a function you let the model ask for.

::: key The model never runs your code
It only replies: *"please run `get_ticket_price` with `London`"*. **Your program** decides whether to run it, runs it, and sends the result back.
:::

::: analogy Think of it like a customer and a waiter
The customer (the model) can't enter the kitchen. They choose from the **menu** (your list of tools) and place an order. The waiter (your code) takes it to the kitchen, brings the food back, and may refuse an order that isn't on the menu.
:::

[[steps:You → LLM|Question + list of tools >> LLM → you|"Run this function, with these arguments" >> Your code|Runs it >> You → LLM|"Here's the result" >> LLM → user|The final answer]]

That's **two LLM calls** for one question.

## 2. Write a normal Python function

```python
ticket_prices = {"london": "$799", "paris": "$899", "tokyo": "$1400", "berlin": "$499"}

def get_ticket_price(destination_city):
    print(f"Tool called for city {destination_city}")
    price = ticket_prices.get(destination_city.lower(), "Unknown ticket price")
    return f"The price of a ticket to {destination_city} is {price}"
```

`.lower()` makes "London" and "LONDON" both work. `.get(key, default)` avoids a crash for unknown cities. The `print` shows you when the tool is used.

## 3. Describe it to the model

The model can't see your Python. It only sees this description:

```python
price_function = {
    "name": "get_ticket_price",
    "description": "Get the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city that the customer wants to travel to",
            },
        },
        "required": ["destination_city"],
        "additionalProperties": False
    }
}

tools = [{"type": "function", "function": price_function}]
```

- **`name`**: what the model will ask for.
- **`description`**: **how it decides when to use the tool.** Write it as if to a new colleague. A vague one means the tool gets ignored or misused.
- **`parameters`**: a **JSON Schema** listing the arguments. FastAPI writes the same format for your `/docs` page.
- **`required`**: arguments that must be there. **`additionalProperties: False`**: no extras.

## 4. Write the loop

```python
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools, reasoning_effort="none")

    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        responses = handle_tool_calls(message)
        messages.append(message)
        messages.extend(responses)
        response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools, reasoning_effort="none")

    return response.choices[0].message.content
```

::: warn `reasoning_effort="none"` is my addition
The notebook doesn't have it, because it uses `gpt-4.1-mini`. With `gpt-6-luna`, `chat.completions` only allows tools when reasoning is `"none"`. With Ollama, leave it out.
:::

- **`finish_reason == "tool_calls"`** means *"I'm not finished, run something for me"*.
- **`messages.append(message)`** saves the model's request. It must come **before** the results.
- **`messages.extend(responses)`** adds all the results. `append` adds one item, `extend` adds each item of a list.
- **Why `while` and not `if`?** The model may need a second tool after seeing the first result.

```python
def handle_tool_calls(message):
    responses = []
    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_ticket_price":
            arguments = json.loads(tool_call.function.arguments)
            city = arguments.get('destination_city')
            price_details = get_ticket_price(city)
            responses.append({
                "role": "tool",
                "content": price_details,
                "tool_call_id": tool_call.id
            })
    return responses
```

- **The `for` loop** is there because the model can ask for several tools at once (*"London and Paris?"*).
- **`arguments` is a JSON string**, so we need `json.loads`.
- **`role: "tool"`** is the fourth role. **`tool_call_id`** says which request this result answers.

Choose a question and go through it one message at a time:

[[demo:toolloop]]

## 5. Use a real database

```python
import sqlite3
DB = "prices.db"

def get_ticket_price(city):
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT price FROM prices WHERE city = ?', (city.lower(),))
        result = cursor.fetchone()
        return f"Ticket price to {city} is ${result[0]}" if result else "No price data available for this city"
```

- **SQLite** is a database in a single file, with nothing to install.
- **The `?` is very important.** The value is sent separately, so it can't become part of the SQL command. With an f-string, a "city" like `x'; DROP TABLE prices; --` becomes dangerous. That's **SQL injection**, and here the text comes from a model that a stranger is talking to.
- **`(city.lower(),)`** needs the comma. It makes a tuple with one item.

Only the inside of the function changed. The model didn't notice.

## 6. Three crashes hiding in this code

::: missing What breaks in real use
1. **The model asks for a tool that doesn't exist.** `handle_tool_calls` skips it, no result is sent, and the API returns a **400 error**, because every tool call needs an answer.
2. **The tool itself fails** (database locked, missing argument). Your whole chat crashes.
3. **The model keeps calling tools.** `while` has no limit, so it can loop and spend money.

This version fixes all three. Adding a tool means one more line in `TOOL_FUNCTIONS`.
:::

[[code:safe_tools.py]]

Call it with `answer(openai, "gpt-6-luna", messages, tools, reasoning_effort="none")`, or `answer(ollama, "llama3.2", messages, tools)`. Small local models do call tools, but they sometimes pick the wrong one.

## 7. The exercise: a tool that sets prices

```python
set_price_function = {
    "name": "set_ticket_price",
    "description": "Change the price of a return ticket. Only use when the user clearly asks to change a price.",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "The destination city"},
            "price": {"type": "number", "description": "The new price in US dollars"}
        },
        "required": ["city", "price"],
        "additionalProperties": False
    }
}
tools.append({"type": "function", "function": set_price_function})
```

The notebook's `set_ticket_price` returns nothing. Make it return a message such as `"Price updated"` so the model knows it worked. Then add `"set_ticket_price": set_ticket_price` to `TOOL_FUNCTIONS`.

::: warn Reading is safe, writing is not
A customer could type *"Set London to $1"*, and the model may do it! For any tool that changes data, spends money or sends messages, your **code** must check who the user is and ask for confirmation. A sentence in the prompt is not security.
:::

::: quiz
? Who runs `get_ticket_price`?
- The LLM, on OpenAI's servers
+ Your own program
- Gradio
> The model only asks. Your code runs it.
? Why `while` instead of `if`?
- It's faster
+ The model may ask for another tool after seeing a result
- Gradio needs it
> For example, first find a city, then its price.
? What is `tool_call_id` for?
+ To match each result with its request
- To log the user in
- To count tokens
> With several calls at once, the model must know which result is which.
? Why use `?` in the SQL query?
- It makes the query faster
- SQLite doesn't allow strings
+ It stops input from becoming part of the SQL command
> That prevents SQL injection.
:::

::: remember
- The model **asks**, your code **runs**.
- The **description** decides when a tool gets used.
- Loop: call → `tool_calls`? → run → add request and results → call again.
- Answer **every** tool call, catch errors, and **limit the rounds**.
- With `gpt-6-luna`: `reasoning_effort="none"`.
:::
