::: learn
- What **prompt caching** is, and how the order of your prompt can cut the cost
- How caching differs at OpenAI, Claude and Gemini
- How two chatbots talk to each other, and why the **roles swap**
- How to add a third bot
:::

*Course: Week 2 Day 1, second half.*

## 1. The Hamlet experiment

The notebook asks Gemini: *"When Laertes asks 'Where is my father?', what is the reply?"*

1. **No context:** the model answers from memory and may be wrong.
2. **Whole play in the prompt:** it can find the real line, but you send tens of thousands of tokens.
3. **Same call again:** most of those tokens should show up as **cached**, and the cost drops.

```python
print(response.usage.prompt_tokens)
print(response.usage.prompt_tokens_details.cached_tokens)
```

## 2. How prompt caching works

The provider saves its work on the **start** of your prompt. If your next prompt **starts with exactly the same text**, it reuses that work. The match runs from the first token and stops at the first difference.

::: analogy Think of it like a school assembly
The headmaster gives the same 20-minute speech before every class. If he records it once, he only has to play it and then answer the new question. But if he changes the **first line** each day, the recording is useless.
:::

So put what **never changes first**, and what changes **last**:

[[demo:caching]]

```python
messages = [
    {"role": "system", "content": RULES + BIG_DOCUMENT},   # same every time
    {"role": "user", "content": question}                  # changes
]
```

::: warn Things that quietly break the cache
A date or time at the top of the system prompt, the user's name at the start, or tools listed in a different order. Move them to the end.
:::

| Provider | How it works | Price |
|---|---|---|
| **OpenAI** (GPT-5.6 and later) | Automatic from 1,024 tokens, kept about 30 minutes | Writing 1.25×, reading **0.1×** the input price |
| **Claude** | Marked with `cache_control`, in the `anthropic` library | Writing 1.25× for 5 minutes or 2× for 1 hour, reading 0.1× or less |
| **Gemini** | Automatic, plus an explicit option | Discount on cached tokens |

The course says OpenAI's cached input is "4× cheaper". That was for `gpt-4.1`. On `gpt-6-luna` it's **10× cheaper** ($0.10 → $0.01).

## 3. Two bots talking

GPT is rude, Claude is polite, and they chat. There are two lists of plain text:

```python
gpt_messages = ["Hi there"]
claude_messages = ["Hi"]
```

**The important idea: each model thinks *it* is the `assistant` and the other one is the `user`.** So the same conversation is built differently for each.

```python
def call_gpt():
    messages = [{"role": "system", "content": gpt_system}]
    for gpt, claude in zip(gpt_messages, claude_messages):
        messages.append({"role": "assistant", "content": gpt})
        messages.append({"role": "user", "content": claude})
    response = openai.chat.completions.create(model=gpt_model, messages=messages)
    return response.choices[0].message.content


def call_claude():
    messages = [{"role": "system", "content": claude_system}]
    for gpt, claude_message in zip(gpt_messages, claude_messages):
        messages.append({"role": "user", "content": gpt})
        messages.append({"role": "assistant", "content": claude_message})
    messages.append({"role": "user", "content": gpt_messages[-1]})
    response = anthropic.chat.completions.create(model=claude_model, messages=messages)
    return response.choices[0].message.content
```

- **`zip`** walks both lists together: first with first, second with second.
- Claude needs **one extra line at the end**. GPT has just spoken, so `gpt_messages` is one longer. `zip` stops at the shorter list and would leave GPT's newest line out.

Step through it and compare what each side sees:

[[demo:twobots]]

Use `claude-haiku-5-5` for `claude_model` and `gpt-6-luna` for `gpt_model`. No Claude key? Use two Ollama models, or the same model with two system prompts.

## 4. Three bots

With three speakers, `user` and `assistant` aren't enough. The trick: put the whole conversation, with names, in **one user message**.

```python
conversation = "Alex: Hi\nBlake: Hello!\nCharlie: Hey both"

user_prompt = f"""
You are Alex, in conversation with Blake and Charlie.
The conversation so far is as follows:
{conversation}
Now respond with what you would like to say next, as Alex.
"""
```

After each reply, add a line: `conversation += f"\nAlex: {reply}"`. Then call the next bot.

::: missing Why this matters for jobs
This is the start of **multi-agent systems**: a writer bot and a critic bot, or a planner and a worker. Always set a **maximum number of turns** (the course uses `range(5)`). Without it, two bots can talk all night on your credit card.
:::

::: quiz
? Where should a big document that never changes go?
+ At the start of the prompt
- At the end
- It doesn't matter
> The cache only matches from the beginning.
? When Claude is replying, what role do GPT's lines have?
- `assistant`
+ `user`
- `system`
> Each model is the assistant in its own view.
? Why does `call_claude` add one more message after the loop?
- To say thank you
+ GPT just spoke, and `zip` leaves out its newest line
- Claude needs two system messages
> `zip` stops at the shorter list.
:::

::: remember
- Cache matches the **exact start** of the prompt. **Fixed first, changing last.**
- Check `cached_tokens` to see if it worked.
- In a two-bot chat, **roles swap** for each bot.
- For three or more, use one user message with names. Always limit the turns.
:::
