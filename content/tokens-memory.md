::: learn
- What a **token** is, with my own sentence cut into tokens
- Why the model forgets you, and the trick that gives it "memory"
- How to work out what a call costs
- Why long chats get slow and expensive
:::

*Course: Week 1 Day 4.*

## 1. Tokens

Models don't read letters or words. They read **tokens**: common chunks of text, each with a number.

```python
import tiktoken

encoding = tiktoken.encoding_for_model("gpt-4.1-mini")
tokens = encoding.encode("Hi my name is Akash and I like banoffee pie")

for token_id in tokens:
    print(token_id, "=", encoding.decode([token_id]))
```

- **`tiktoken`** is OpenAI's tokenizer. It runs on your computer and is free.
- **`encode`** turns text into numbers. **`decode`** turns numbers back into text.

These are real tokens from that tokenizer. Try each sentence.

[[demo:tokens]]

What to notice:

- **Common words are one token.** The space before a word is part of the token: `" name"`.
- **Rarer words get split.** "Akash" became `Ak` + `ash`, and "banoffee" became `ban` + `offee`.
- **Numbers are cut into groups of up to 3 digits**, one reason models slip on big sums.
- **Other languages often use more tokens** than the same idea in English.
- **"strawberry" is `st` + `raw` + `berry`.** The model never sees single letters, so counting the r's is hard.

A useful guess for English: **1 token ≈ 4 characters ≈ ¾ of a word**, so 1,000 tokens is about 750 words. Every model family has its own tokenizer, so counts differ a little.

## 2. The model has no memory

Call it twice:

```python
openai.chat.completions.create(model=MODEL, messages=[
    {"role": "user", "content": "Hi! I'm Akash!"}])

openai.chat.completions.create(model=MODEL, messages=[
    {"role": "user", "content": "What's my name?"}])
```

The second reply is *"I don't know your name"*. Every call is **stateless**: it starts from zero. The fix is to **send the whole conversation again, every time**:

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant"},
    {"role": "user", "content": "Hi! I'm Akash!"},
    {"role": "assistant", "content": "Hi Akash! How can I help?"},
    {"role": "user", "content": "What's my name?"}
]
```

Try both ways. Watch what is actually sent:

[[demo:memory]]

::: analogy Think of it like a doctor who forgets every patient
Each visit, the doctor remembers nothing, so you bring your **full file** and they read it from page one. They seem to know you well, but it's all in the file. The thicker the file, the longer (and costlier) the visit.
:::

## 3. What does it cost?

You pay for **input tokens** (what you send) and **output tokens** (what it writes). Output costs more. Prices are per **1 million** tokens:

| Model | Input | Cached input | Output |
|---|---|---|---|
| `gpt-6-luna` | $0.10 | $0.01 | $0.50 |
| `claude-haiku-5-5` (prompts up to 100K tokens) | $0.10 | $0.01 | $0.50 |
| `claude-sonnet-5-5` | $2.00 | $0.10 | $10.00 |
| Ollama on your computer | Free | Free | Free |

*Checked 7 December 2026. Look at the provider's pricing page before a real project.*

```python
cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
```

**Example:** 2,000 tokens in and 500 out on `gpt-6-luna` = (2,000 × 0.10 + 500 × 0.50) ÷ 1,000,000 = **$0.00045**. A thousand such calls cost about 45 cents.

Because the history is re-sent every turn, a long chat costs more than you'd expect. Change the numbers:

[[demo:cost]]

## 4. The context window

The **context window** is the most tokens the model can handle in one call: system prompt, history, documents **and** the answer. Go over it and you get an error, or with Ollama the text is silently cut.

::: missing Keeping long chats under control
The course sends the full history forever. Real apps limit it:

| Method | How | Downside |
|---|---|---|
| **Sliding window** | Keep the system message and the last 10 or so messages | Forgets the start |
| **Summary** | Ask a cheap model to summarize old messages, and keep the summary | Loses detail |
| **Retrieval** | Store old messages, fetch only the relevant ones | More work (Week 5 ideas) |

A bigger window isn't a reason to fill it. Models often miss details buried in very long prompts, and you pay for every token. The *Reliable calls* station has a ready `trim_history` function.
:::

::: quiz
? Why can a chatbot remember your name?
- The model saves it in its weights
+ The app sends the earlier messages again each time
- The API keeps a list of users
> Each call is stateless. The memory is in the messages you send.
? About how many tokens is 750 English words?
- 100
+ 1,000
- 7,500
> 1 token is about three quarters of a word.
? A chat has 20 turns. What happens to input cost per turn?
+ It grows, because the history gets longer
- It stays the same
- It drops to zero
> Turn 20 sends all 19 earlier turns again.
:::

::: remember
- Models read **tokens**, not words or letters.
- Every call is **stateless**. "Memory" = sending the history again.
- Cost = input + output tokens, and output costs more.
- Limit the history in real apps.
:::
