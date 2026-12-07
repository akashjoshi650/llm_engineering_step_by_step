::: learn
- How `gr.ChatInterface` works, and what `history` looks like
- The one line at the heart of every chatbot
- How to give a bot a job using the system prompt
- How to add information only when it's needed (the seed of **RAG**)
:::

*Course: Week 2 Day 3.*

## 1. The "bananas" bot

```python
def chat(message, history):
    return "bananas"

gr.ChatInterface(fn=chat, type="messages").launch()
```

A silly bot, but it teaches the rule. Gradio calls your function with two things:

- **`message`**: what the user just typed (a string).
- **`history`**: everything said before (a list of dicts).

You return the reply, and Gradio draws the bubbles and keeps the history.

```python
history = [
    {"role": "user", "content": "Hi, I'm Akash"},
    {"role": "assistant", "content": "Hello Akash!"}
]
```

That's the same shape the LLM wants. `type="messages"` asks for this format, and Gradio 5 needs it. The course is pinned to Gradio 5; Gradio 6 removed this option, so don't upgrade in the middle of the course.

## 2. The real chatbot

```python
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content
```

**Line 1: clean the history.** Gradio adds extra keys such as `metadata`. Some providers reject keys they don't know, so we keep only `role` and `content`.

**Line 2 is the heart of every chatbot:**

[[steps:System|Rules, always first >> History|Everything said before >> New message|Always last]]

`+` joins the three lists into one. This is the "memory" trick from Week 1.

## 3. With streaming

```python
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    stream = openai.chat.completions.create(model=MODEL, messages=messages, stream=True)
    response = ""
    for chunk in stream:
        response += chunk.choices[0].delta.content or ''
        yield response
```

Two changes: `stream=True`, and `yield` in a loop instead of `return`.

## 4. Give it a job: the clothes shop

```python
system_message = """You are a helpful assistant in a clothes store. You should try to gently encourage
the customer to try items that are on sale. Hats are 60% off, and most other items are 50% off.
For example, if the customer says 'I'm looking to buy a hat',
you could reply something like, 'Wonderful - we have lots of hats - including several that are part of our sales event.'
Encourage the customer to buy hats if they are unsure what to get."""
```

| Part of the prompt | Does what |
|---|---|
| "assistant in a clothes store" | **Role** |
| "gently encourage" | **Tone** |
| "Hats are 60% off" | **Facts** it couldn't know |
| "For example, if the customer says…" | **One-shot example** |
| "if they are unsure" | **What to do in a tricky case** |

Then the course adds a rule: *"If the customer asks for shoes, say shoes are not on sale today"*. You changed how the app behaves without changing code.

## 5. Add facts only when needed

```python
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    relevant_system_message = system_message
    if 'belt' in message.lower():
        relevant_system_message += " The store does not sell belts; if you are asked for belts, be sure to point out other items on sale."
    messages = [{"role": "system", "content": relevant_system_message}] + history + [{"role": "user", "content": message}]
```

When the user mentions a belt, we slip in the belt fact.

::: key This is RAG in its simplest form
**Look at the question → find the right facts → add them to the prompt → answer.** That's *retrieval-augmented generation*. Here the "search" is an `if`. In Week 5 it becomes a search by meaning across thousands of documents.
:::

::: warn Three weak points of the `if 'belt'` trick
1. *"Do you have something to hold up my trousers?"* has no "belt", so it fails. Search by meaning fixes this.
2. If the next message is *"Why not?"*, the belt fact is gone, because only the newest message is checked.
3. Changing the **system** prompt breaks prompt caching. Adding the fact to the **last user message** keeps the cached part the same.
:::

::: missing Before real customers use it
- **Limit the history** so cost doesn't keep growing (`trim_history` in *Reliable calls*).
- **Say what it must not do**: promise refunds, invent discounts, discuss other topics. In 2024 a tribunal made Air Canada pay a customer because its website chatbot gave wrong refund information.
- **Never put secrets in the system prompt.** Users can often trick a model into revealing it.
- **Offer a human**: *"If you're not sure, offer to connect them with our team."*
:::

::: try Practice
Turn the shop bot into a helper for something you know: your gym, a cafe, or OnceHub-style meeting booking. Write the role, tone, three facts, one example and one "don't".
:::

::: quiz
? In what order do the messages go?
+ System, history, new message
- New message, history, system
- History, system, new message
> Rules first, the newest question last.
? Why do we rebuild `history` with only `role` and `content`?
- To make it shorter
+ Gradio adds extra keys that some providers reject
- To hide the user's name
> It keeps the request clean for every provider.
? Adding facts to the prompt based on the question is the basic idea of…
- Fine-tuning
+ RAG
- Streaming
> Retrieve, add, generate.
:::

::: remember
- `chat(message, history)` returns or yields the reply.
- **`system + history + new message`** is every chatbot.
- A good system prompt has role, tone, facts, an example and limits.
- Adding relevant facts on demand is the seed of **RAG**.
:::
