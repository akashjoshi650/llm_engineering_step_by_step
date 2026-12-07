::: learn
- Which errors you'll meet, and what each one means
- What **retries** and **backoff** are
- How to log time, tokens and cost for every call
- How to keep chat history short
- How to make many calls at once with `async`
:::

*Extra station. Notebooks assume everything works. Real apps can't.*

## 1. The errors you'll meet

| Code | Meaning | What to do |
|---|---|---|
| **400** | Something in your request is wrong | Read the message: a bad setting, a missing tool result, or too many tokens |
| **401** | Wrong or missing key | Check `.env`, and restart the kernel |
| **404** | Model not found | It may be switched off. Check the name. |
| **429** | Too many requests, **or no credit left** | Wait and retry, or check billing |
| **500, 503** | The provider has a problem | Retry |
| Connection error | No internet, or Ollama isn't running | Run `ollama serve` |

**Retry only temporary errors** (429, 5xx, connection). A 400, 401 or 404 fails the same way every time.

## 2. Retries with backoff

If a server is busy, retrying instantly makes it worse. **Exponential backoff** waits longer each time, for example 0.5 s, 1 s, 2 s, 4 s. A little randomness (**jitter**) stops thousands of apps from retrying at the same moment.

[[demo:backoff]]

The `openai` client **does this for you**. The default is 2 retries. The default timeout is **10 minutes**, which is far too long for a web page, so set your own:

```python
client = OpenAI(timeout=30, max_retries=3)
```

## 3. One function for every call

Use one `ask` function in your whole project, so logging and error handling live in one place:

[[code:reliable.py]]

A line in the log looks like this:

```text
gpt-6-luna | 1.4s | in 1000 out 100 | $0.000114 | stop
```

- **`perf_counter`** measures time accurately.
- **`from None`** hides the long technical traceback behind a clear message.
- **`trim_history`** keeps the system message and the last few turns. It starts on a `user` message, because some providers reject a chat that starts with the assistant. Use it on normal chat history, not in the middle of a tool loop: a tool result without its request causes a 400.

::: tip What to watch in a real app
**Cost per user per day, slowest answers, error rate, and cut-off answers.** Tools like **Langfuse** (open source) record all this and every prompt. It's a good line on a CV.
:::

## 4. Many calls at once

Summarizing 20 pages one by one at 3 seconds each takes a minute. While one call waits for the network, Python could start the others. That's `async`:

```python
import asyncio
from openai import AsyncOpenAI

client = AsyncOpenAI()
limit = asyncio.Semaphore(5)

async def summarize(text):
    async with limit:
        response = await client.chat.completions.create(
            model="gpt-6-luna",
            messages=[{"role": "user", "content": f"Summarize in one line:\n{text}"}]
        )
        return response.choices[0].message.content

async def main(pages):
    return await asyncio.gather(*[summarize(page) for page in pages])

summaries = await main(pages)
```

- **`await`** means *"wait for this, and let others work meanwhile"*.
- **`gather`** runs them together and keeps the order.
- **`Semaphore(5)`** allows only 5 at a time, so you don't hit the rate limit.
- A notebook allows `await` directly. In a `.py` file, use `asyncio.run(main(pages))`.

::: analogy Think of it like making tea for guests
You don't boil water for one cup, serve it, then start the next. You put five cups on and wait once.
:::

Work that isn't urgent can go through a **Batch API**, which costs half as much and returns within a day.

## 5. Six ways to lower the bill

1. Use the **smallest model** that passes your tests.
2. Set **`reasoning_effort`** to `none` or `low` for simple work.
3. Put fixed text first, for **prompt caching**.
4. Ask for **short answers**. Output costs the most.
5. **Save answers** to repeated questions and don't call again.
6. **Trim** the history and scraped pages.

::: quiz
? Which error is worth retrying?
- 401 wrong key
+ 503 server problem
- 404 model not found
> Temporary problems may go away. A wrong key won't fix itself.
? Why wait longer after each retry?
+ To give a busy server time to recover
- To save tokens
- Because Python is slow
> That's exponential backoff.
? What does `Semaphore(5)` do?
- Retries 5 times
+ Allows at most 5 calls at the same time
- Waits 5 seconds
> It protects you from rate limits.
:::

::: remember
- Retry **429, 5xx and connection** errors. Not 400, 401 or 404.
- Set your own **timeout**.
- Log **time, tokens, cost and finish reason** for every call.
- Use `async` + a semaphore for many calls.
:::
