::: learn
- What an **endpoint** is, and what the `openai` package really does
- How one client can talk to OpenAI, Gemini, Claude and Ollama
- How to run a model **free on your own computer**
- How to read a raw API reply, including hidden **reasoning tokens**
:::

*Course: Week 1 Day 2.*

## 1. What happens under the hood

An LLM call is an ordinary web request. An **endpoint** is the web address that accepts it. You can call it without the `openai` package:

```python
import requests

headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
payload = {
    "model": "gpt-6-luna",
    "messages": [{"role": "user", "content": "Tell me a fun fact"}]
}
response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
response.json()["choices"][0]["message"]["content"]
```

- **`headers`** carry your key. `Bearer` means *"whoever holds this key is allowed in"*.
- **`payload`** is the data: which model, and the messages.
- **`POST`** is the HTTP method for sending data, the same one you use in FastAPI.
- The reply is JSON, so you read it with `["choices"][0]...`.

The **`openai` package is only a wrapper** around this request. There's no AI inside it. It adds nicer Python objects, retries and streaming.

[[steps:Your Python|`openai.chat.completions.create()` >> HTTPS POST|`/v1/chat/completions` + key + JSON >> Provider's servers|The model runs here, on GPUs >> JSON reply|Turned into `response.choices[0]…`]]

## 2. Reading a real reply

This is from my own notebook. The question was *"Tell me a fun fact"*:

```json
{
  "model": "gpt-5-nano-2025-08-07",
  "choices": [{
    "message": {"role": "assistant", "content": "Bananas are berries, while strawberries aren't. ..."},
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 11,
    "completion_tokens": 765,
    "total_tokens": 776,
    "completion_tokens_details": {"reasoning_tokens": 704}
  }
}
```

- **`prompt_tokens: 11`**: what I sent.
- **`completion_tokens: 765`**: what I paid for as output.
- **`reasoning_tokens: 704`**: most of that output was hidden "thinking". Only about 61 tokens were for the visible answer.

::: missing Always look at `usage` and `finish_reason`
**Reasoning models bill their hidden thinking as output.** Here, 92% of the output tokens for a fun fact were invisible. For easy tasks, pass `reasoning_effort="none"` (on `gpt-6-luna`) or `"low"`.

**`finish_reason`** says why the model stopped:

| Value | Meaning |
|---|---|
| `stop` | It finished normally |
| `length` | It hit the output limit, so the **answer is cut off** |
| `tool_calls` | It wants you to run a tool (Week 2 Day 4) |
| `content_filter` | A safety filter stopped it |
:::

## 3. One client, many companies

OpenAI's format became so popular that other companies copied it. These are **OpenAI-compatible endpoints**. You keep the same client and change two things: `base_url` and `api_key`.

```python
gemini = OpenAI(base_url="https://generativelanguage.googleapis.com/v1beta/openai/", api_key=google_api_key)
response = gemini.chat.completions.create(
    model="gemini-3.1-flash-lite",
    messages=[{"role": "user", "content": "Tell me a fun fact"}]
)
```

The class is called `OpenAI`, but **no OpenAI model is used** here.

::: analogy Think of it like a phone charger
USB-C became the standard, so one cable charges phones from many brands. The OpenAI format is the USB-C of LLMs. The plug fits everywhere, but a special feature of one brand may not work through it.
:::

## 4. Ollama: a free model on your computer

**Ollama** downloads open models and serves them at `http://localhost:11434`. `localhost` means "this computer".

```bash
ollama pull llama3.2
ollama run llama3.2
ollama list
ollama serve
```

`pull` downloads a model, `run` chats in the terminal, `list` shows what you have, and `serve` starts the server if it isn't running.

```python
ollama = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
response = ollama.chat.completions.create(
    model="llama3.2",
    messages=[{"role": "user", "content": "Tell me a fun fact"}]
)
```

The `api_key` can be any text. Ollama ignores it, but the client won't start without one.

| | Paid API | Ollama |
|---|---|---|
| Cost | Per token | Free (your electricity) |
| Quality | Highest | Lower with small models |
| Privacy | Your data goes to the company | Data stays on your computer |
| Speed | Usually fast | Depends on your RAM and GPU |
| Switched off by the company? | Yes, as we just saw | No |

::: warn A small model can sound sure and be wrong
My llama3.2 fun fact said honey lasts because enzymes *"break down its own antibacterial compounds"*. That's backwards: honey keeps because it has very little water, is acidic, and its enzymes **help make** an antibacterial substance. Check facts from any model, and from small ones most of all.
:::

## 5. My homework: a local summarizer

My version fetches the page, cleans it and sends it to llama3.2:

```python
def get_website_text(url):
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)
```

It's good work: a timeout, an error check, and menus removed. The system prompt also says *"Do not add information that is not present in the text"*, which fights hallucination.

::: missing Long pages get silently cut in Ollama
This function has no length limit, and Wikipedia pages are long. Ollama uses a limited context by default (`num_ctx`). Text that doesn't fit is **dropped without an error**, so the summary may miss part of the page. Two fixes:

1. Cut the text yourself, for example `text[:8000]`.
2. Make a model with a bigger window. Create a file called `Modelfile` with these two lines:

```text
FROM llama3.2
PARAMETER num_ctx 8192
```

Then run `ollama create llama3.2-8k -f Modelfile` and use `model="llama3.2-8k"`. A bigger window needs more RAM.
:::

::: quiz
? What's inside the `openai` Python package?
- A small copy of GPT
+ Code that sends web requests and reads the replies
- Your API key
> It's a client library. The model runs on the provider's servers.
? What do you change to use Ollama instead of OpenAI?
+ `base_url`, `api_key` and the model name
- The whole program
- The Python version
> The format is the same, so the rest of the code stays.
? `finish_reason` is `length`. What does it mean?
- The answer is perfect
- The prompt was too short
+ The answer was cut off by the output limit
> Raise the limit or ask for something shorter.
:::

::: remember
- An LLM call is a **POST request with JSON**.
- `base_url` + `api_key` + model name = a different provider.
- Ollama lives at **`http://localhost:11434/v1`**. Free and private.
- Read **`usage`** (cost) and **`finish_reason`** (was it complete?).
:::
