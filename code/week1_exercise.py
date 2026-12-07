"""Week 1 exercise: a tutor that explains a technical question.

python week1_exercise.py            -> free, uses Ollama
python week1_exercise.py openai     -> uses OpenAI (needs OPENAI_API_KEY in .env)
"""
import sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

SYSTEM = """You are a patient Python tutor.
Explain what the code does in plain words, then why someone would write it,
then show a simpler version. Keep it under 200 words."""

QUESTION = """Please explain what this code does and why:
yield from {book.get("author") for book in books if book.get("author")}"""


def pick_model(name):
    if name == "openai":
        return OpenAI(), "gpt-6-luna"
    return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama"), "llama3.2"


def explain(question, name="ollama"):
    client, model = pick_model(name)
    stream = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": question},
        ],
        stream=True,
    )
    answer = ""
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content or ""
        answer += piece
        print(piece, end="", flush=True)
    print()
    return answer


if __name__ == "__main__":
    explain(QUESTION, sys.argv[1] if len(sys.argv) > 1 else "ollama")
