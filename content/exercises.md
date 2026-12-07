::: learn
- A full solution for the **Week 1 exercise** (try it yourself first!)
- A full solution for the **Week 2 exercise**, with streaming, a model switch and a tool
- 20 interview questions with short answers
- A one-page cheat sheet
:::

## 1. Week 1 exercise: the tech tutor

**The task:** a tool that takes a technical question and explains it, using both GPT and Llama, with streaming.

::: try Try it yourself first (30 minutes)
You have every piece already: the client, two roles, `stream=True` and the loop. Write it without looking, then compare.
:::

[[code:week1_exercise.py]]

What's worth noticing:

- **`pick_model`** returns the client **and** the model name together, so you can't mix them up (the bug from my brochure exercise).
- **`if not chunk.choices`** skips the empty chunks that some providers send.
- **`print(piece, end="", flush=True)`** prints without a new line, immediately.

**And the answer to the question itself?** `{book.get("author") for book in books if book.get("author")}` is a **set comprehension**: it collects every author that isn't missing, without repeats. `yield from` then hands them out one at a time.

## 2. Week 2 exercise: the tutor with a UI

**The task:** add Gradio, streaming, a system prompt, a model switch, and a tool as a bonus.

[[code:week2_exercise.py]]

The new part is **streaming and tools together**. A tool call also arrives in pieces: first the name, then the arguments a few letters at a time (`{"te`, `rm": `, `"tok`, `en"}`). So we:

1. Collect the pieces in `calls`, one entry per `index`.
2. Show text immediately if there is any.
3. When the stream ends with no tool calls, we're finished.
4. Otherwise, save the request, run the tools, and go round again.

**Ideas to make it yours:** let the tool read these notes instead of a small glossary, or add your voice assistant for speech.

## 3. Interview questions

### Basics

**1. What is a token?** A chunk of text the model reads and writes, about ¾ of an English word. Price and context limits are counted in tokens.

**2. Does an LLM remember earlier calls?** No. Each call is stateless. The app sends the history again.

**3. System message or user message?** The system message sets role, rules and tone. The user message holds the request and its data.

**4. What is temperature?** How random the choice of the next token is. Low for facts and code, higher for ideas.

**5. What is a hallucination, and how do you reduce it?** A false statement that sounds sure. Give it facts (RAG or tools), allow "I don't know", and check the answers.

**6. What is the context window?** The most tokens in one call, input and output together.

**7. Open model or API?** Open: private, no fee per token, you control it, but you need hardware. API: best quality, no setup, pay per use.

### Building

**8. How does tool calling work?** The model returns a function name and arguments. My code runs it, sends the result as a `tool` message, and the model writes the answer.

**9. What if the model calls a tool that doesn't exist?** Send back an error as the tool result. Every call needs a reply. Limit the number of rounds.

**10. JSON mode or Structured Outputs?** JSON mode gives valid JSON. Structured Outputs also follows my schema.

**11. Why stream?** The first words appear sooner, so it feels faster. The total time is the same.

**12. How does prompt caching work?** The provider reuses work for an identical start of the prompt. Put fixed text first and changing text last.

**13. How do you handle a chat that gets too long?** Keep the last few turns, summarize older ones, or store and search them.

**14. How do you lower cost?** Smaller model, less reasoning, caching, shorter output, saved answers, batch jobs.

### Production

**15. What is prompt injection?** Text from a user or document that makes the model ignore your instructions. Limit permissions, check in code and confirm actions, because prompts alone can't stop it.

**16. How do you test an LLM app?** A fixed set of real questions, code checks where possible, an LLM judge for the rest, and a run after every change.

**17. The API returns 429. What do you do?** Retry with exponential backoff and jitter, limit how many calls run at once, and check the quota.

**18. How do you choose a model?** Test several on my own questions, compare quality, speed and cost, and take the cheapest that passes.

**19. RAG or fine-tuning?** RAG for facts that change or are private. Fine-tuning for style, format or a narrow skill. Try prompting first, then RAG.

**20. A provider switches off your model. What now?** The name is in one setting. Run the evals on the replacement, fix what changed (for example `reasoning_effort` with tools), then release. This really happened in this course.

## 4. Cheat sheet

```python
# One call
response = client.chat.completions.create(model=MODEL, messages=messages)
response.choices[0].message.content

# Streaming
for chunk in client.chat.completions.create(model=MODEL, messages=messages, stream=True):
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="")

# Chatbot memory
messages = [system] + history + [new_message]

# Free local model
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# Typed output
client.chat.completions.parse(model=MODEL, messages=messages, response_format=MyPydanticModel)

# Tools with gpt-6-luna
client.chat.completions.create(model="gpt-6-luna", messages=messages, tools=tools, reasoning_effort="none")
```

## 5. Are you ready for Week 3?

You should be able to say yes to these:

1. I can write a streaming call from memory.
2. I can explain why a chatbot "remembers".
3. I can draw the tool loop on paper.
4. I've built one small app of my own, not the airline.
5. I know what each call costs.

Missing one? Go back to that station first. The later weeks use all five.

::: quiz
? The company's return policy changes every month. What fits best?
+ RAG
- Fine-tuning
- A higher temperature
> Facts that change belong in documents you look up.
? Streaming with tools: how do the tool arguments arrive?
- All at once
+ In small pieces that you join together
- As a Python dict
> Join the strings, then `json.loads`.
? What's the first thing to do when your provider retires a model?
- Rewrite the app
+ Change the name in one place and run your evals
- Wait
> Evals tell you what the new model does differently.
:::

::: remember
- Keep a **client and its model name together**.
- Streaming + tools: collect the pieces, then run.
- Try **prompting → RAG → fine-tuning**, in that order.
- Next: Week 3, open models on Google Colab.
:::
