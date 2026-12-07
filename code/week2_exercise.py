"""Week 2 exercise: a tutor with a Gradio chat, streaming, a model switch and a tool.

python week2_exercise.py
"""
import json
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

SYSTEM = """You are a patient tutor for someone learning LLM engineering.
Use the get_definition tool when the user asks what a term means.
Answer in markdown, under 200 words."""

GLOSSARY = {
    "token": "A chunk of text, often part of a word. Models read and write tokens.",
    "context window": "The most tokens a model can handle in one call, input and output together.",
    "temperature": "A setting for randomness when the model picks the next token.",
}


def get_definition(term):
    return GLOSSARY.get(term.lower().strip(), "Not in the glossary. Explain it yourself.")


TOOLS = [{"type": "function", "function": {
    "name": "get_definition",
    "description": "Look up an LLM engineering term in the course glossary.",
    "parameters": {
        "type": "object",
        "properties": {"term": {"type": "string", "description": "The term, for example 'token'"}},
        "required": ["term"],
        "additionalProperties": False,
    },
}}]


def pick_model(choice):
    if choice == "GPT-6 Luna":
        # This model only allows tools in Chat Completions when reasoning is off.
        return OpenAI(), {"model": "gpt-6-luna", "reasoning_effort": "none"}
    return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama"), {"model": "llama3.2"}


def chat(message, history, choice):
    client, settings = pick_model(choice)
    messages = [{"role": "system", "content": SYSTEM}]
    messages += [{"role": h["role"], "content": h["content"]} for h in history]
    messages.append({"role": "user", "content": message})

    for _ in range(4):                                   # at most 4 rounds of tools
        stream = client.chat.completions.create(messages=messages, tools=TOOLS, stream=True, **settings)
        text, calls = "", {}
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta.content:
                text += delta.content
                yield text
            for part in delta.tool_calls or []:          # a tool call also arrives in pieces
                call = calls.setdefault(part.index, {"id": "", "name": "", "arguments": ""})
                call["id"] = part.id or call["id"]
                call["name"] = part.function.name or call["name"]
                call["arguments"] += part.function.arguments or ""
        if not calls:
            return
        messages.append({"role": "assistant", "content": text or None, "tool_calls": [
            {"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": c["arguments"]}}
            for c in calls.values()]})
        for c in calls.values():
            try:
                result = get_definition(**json.loads(c["arguments"]))
            except (json.JSONDecodeError, TypeError):
                result = "Error: bad arguments"
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": result})
    yield "Sorry, I got stuck. Please ask again."


ui = gr.ChatInterface(
    fn=chat,
    type="messages",
    title="LLM Tutor",
    additional_inputs=[gr.Dropdown(["Llama 3.2 (free)", "GPT-6 Luna"], value="Llama 3.2 (free)", label="Model")],
)

if __name__ == "__main__":
    ui.launch(inbrowser=True)
