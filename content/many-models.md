::: learn
- How to connect to OpenAI, Claude, Gemini, Groq and others with the same code
- What **reasoning effort** does, with the coin and bookworm puzzles solved
- What **OpenRouter**, **LangChain** and **LiteLLM** are for
- How to compare models fairly
:::

*Course: Week 2 Day 1, first half.*

## 1. One client per provider

```python
openai = OpenAI()
anthropic = OpenAI(api_key=anthropic_api_key, base_url="https://api.anthropic.com/v1/")
gemini = OpenAI(api_key=google_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
groq = OpenAI(api_key=groq_api_key, base_url="https://api.groq.com/openai/v1")
openrouter = OpenAI(api_key=openrouter_api_key, base_url="https://openrouter.ai/api/v1")
ollama = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
```

You **don't need all these keys**. Ollama is free, and Gemini, Groq and OpenRouter usually have free tiers. Skip any cell whose key you don't have.

| Name | What it is |
|---|---|
| **OpenAI** | GPT models |
| **Anthropic** | Claude models |
| **Google** | Gemini models |
| **DeepSeek** | Strong, cheap models from China, many of them open |
| **Groq** (with a q) | A company with very fast chips that runs *open* models |
| **Grok** (with a k) | The model made by xAI. Nothing to do with Groq! |
| **OpenRouter** | One key and one bill for hundreds of models |

The course prints `api_key[:8]`, only the first few characters. That's the right way to check a key loaded without showing it.

## 2. Reasoning effort

```python
response = openai.chat.completions.create(
    model="gpt-6-luna",
    messages=easy_puzzle,
    reasoning_effort="low"
)
```

On `gpt-6-luna` the values are `none`, `low`, `medium` (the default), `high`, `xhigh` and `max`. The course uses `"minimal"`, which belonged to the older GPT-5 models. Use `"none"` now.

More effort = more hidden thinking tokens = slower and costlier, but better at hard problems.

### Puzzle 1: the coins

*You toss 2 coins. One of them is heads. What's the probability the other is tails?*

Two coins can land 4 ways: HH, HT, TH, TT. "One is heads" removes TT. Of the 3 left, two have a tail, so the answer is **2/3**. Quick guessers say 1/2.

### Puzzle 2: the bookworm

*Two volumes stand side by side. Pages are 2 cm thick per volume, each cover is 2 mm. A worm eats from the first page of volume 1 to the last page of volume 2. How far?*

Picture books on a shelf with the spines facing you. The **first page** of volume 1 is on its **right** side, touching volume 2. The **last page** of volume 2 is on its **left** side, touching volume 1. Only two covers are between them: **4 mm**.

::: key Why use puzzles like these?
They look easy but punish fast guessing, so you can see reasoning help. One caution: famous puzzles are probably in the training data, so a model may be *remembering*. Test with your own questions.
:::

The **share or steal** game in the notebook shows something else: models have different "personalities", because each company trains them differently.

## 3. The providers' own libraries

```python
from anthropic import Anthropic

client = Anthropic()
response = client.messages.create(
    model="claude-haiku-5-5",
    messages=[{"role": "user", "content": "Describe the color blue in 1 sentence"}],
    max_tokens=1000
)
print(next(block.text for block in response.content if block.type == "text"))
```

Differences from OpenAI's format: **`max_tokens` is required**, the system prompt is a separate `system="..."` argument, and the reply is a list of blocks. The first block may be thinking, so we pick the text one.

::: missing What you lose through the compatible endpoint
With Claude through the `OpenAI` client: **no prompt caching**, `reasoning_effort` is ignored, `response_format={"type": "json_object"}` gives a **400 error**, and on newer models so does a `temperature` below 1. It's great for comparing models. For a real Claude product, use the `anthropic` library.
:::

## 4. Routers and frameworks

| Tool | What it is | Use it when |
|---|---|---|
| **OpenRouter** | A website that passes your call to many models | You want to try many models with one key |
| **LiteLLM** | A small Python library: one `completion()` for everyone, with cost included | You switch providers and want simple code |
| **LangChain** | A big framework with many ready parts | You use its document loaders, retrievers or agents (Week 5) |

```python
from litellm import completion

response = completion(model="openai/gpt-6-luna", messages=tell_a_joke)
print(response.choices[0].message.content)
print(response.usage.total_tokens)
print(response._hidden_params["response_cost"])
```

The model name is `provider/model`. If LiteLLM is older than the model, it won't know the price and the cost can be missing. Update it with `uv add --upgrade-package litellm litellm`.

::: tip Start without a framework
You learn more from plain API calls, and bugs are easier to find. Add LangChain when you can say exactly what it saves you. Interviewers like hearing that.
:::

## 5. How to compare models fairly

The notebook sends one joke to each model. That's fun, but not a test.

1. Write **10 to 20 real questions** from your own project, with the answers you expect.
2. Send exactly the **same prompt** to each model.
3. Record **correct answers, time and cost**.
4. Pick the **cheapest model that passes**.

The *Safety & evals* station has a small script for this.

::: quiz
? What's the difference between Groq and Grok?
- They're the same
+ Groq is a company that runs open models fast; Grok is xAI's model
- Groq is the paid version of Grok
> Q for quick chips, K for xAI's model.
? What does higher `reasoning_effort` usually cost you?
+ More output tokens and more waiting
- Nothing
- A shorter context window
> Hidden thinking is billed as output.
? Which is the best way to choose a model?
- Take the newest
- Ask it one joke
+ Test several on your own questions and take the cheapest that passes
> Your task is the only benchmark that matters.
:::

::: remember
- Same client, different **`base_url`** and key.
- `reasoning_effort`: **none** for easy tasks, higher for hard ones.
- **LiteLLM** = light, **LangChain** = heavy, **OpenRouter** = one key for many models.
- Compatible endpoints are handy but don't support everything.
:::
