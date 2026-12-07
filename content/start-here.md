::: learn
- What LLM engineering is, and what you build in Weeks 1 and 2
- **Which model names in the course no longer work, and what to type instead**
- How the project is set up: `uv`, `.venv`, `.env` and the notebook kernel
- The words you'll hear all the time: LLM, prompt, token, API, inference
:::

These are my notes for Ed Donner's **LLM Engineering** course. They follow the notebooks in `week1` and `week2`, explain every idea in plain words, and add what the course leaves out. If you know basic Python, you're ready.

## Read this first: model names that changed

AI companies switch old models off. The course was recorded earlier, so some names in the notebooks give a **"model not found"** error. Checked on **7 December 2026**:

| The notebook says | Status | Type this instead |
|---|---|---|
| `gpt-5-nano` | Off from **11 Dec 2026** | `gpt-6-luna` |
| `gpt-5-mini` | Off from **11 Dec 2026** | `gpt-6.1-terra`, or the cheaper `gpt-6-luna` |
| `gpt-5` | Off from **11 Dec 2026** | `gpt-6.2-sol` |
| `gpt-4.1-nano` | **Already off** | `gpt-6-luna` |
| `gpt-4.1-mini`, `gpt-4o-mini` | Off from **14 Jan 2027** | `gpt-6-luna` |
| `gpt-image-1-mini` | **Already off** (1 Dec 2026) | `gpt-image-2.6-flare` or `gpt-image-2.6-sunburst` |
| `gpt-4o-mini-tts` | Off from **6 Jan 2027** | See the Images & voice station |
| `claude-sonnet-4-5-20250929` | **Already off** (30 Nov 2026) | `claude-sonnet-5-5`, or the cheaper `claude-haiku-5-5` |
| `gemini-3.1-flash-lite` | Works until May 2027 | No change needed |
| `llama3.2` in Ollama | **Always works** | It's a file on your own computer |

::: tip Put the name in one place
Write `MODEL = "gpt-6-luna"` once at the top of the notebook and use `model=MODEL` everywhere. Next time a model is switched off, you change one line.
:::

::: warn GPT-6 Luna needs one extra setting for tools
With `gpt-6-luna`, tool calling through `chat.completions` only works if you also pass **`reasoning_effort="none"`**. You'll need this in Week 2 Day 4.
:::

## LLM engineering in one minute

An **LLM** (large language model) is a program that reads text and predicts what comes next. Companies like OpenAI, Anthropic, Google and Meta train them. **You don't train one.** You build useful software around it: choose a model, send it the right text, give it data and tools, check the answer, and keep cost low.

[[steps:Your code|Collects the data and writes the prompt >> LLM|Reads it, writes an answer >> Your code|Checks the answer, shows it or acts on it]]

::: analogy Think of it like hiring a brilliant new intern
The intern has read almost everything, but knows nothing about *your* company and forgets every conversation the moment it ends. Your job is to give clear instructions (**the prompt**), hand over the right papers (**context**), give them a phone to call other departments (**tools**), and check their work (**evals**).
:::

## What you build

| When | Project | Main idea |
|---|---|---|
| Week 1 Day 1 | Website summarizer | Your first API call |
| Week 1 Day 2 | The same, free and local | Endpoints and Ollama |
| Week 1 Day 4 | Token and memory experiments | Every call starts from zero |
| Week 1 Day 5 | Company brochure maker | JSON, two calls in a chain, streaming |
| Week 2 Day 1 | Two chatbots arguing | Many models, message history |
| Week 2 Day 2 | Web UIs | Gradio |
| Week 2 Day 3 | Shop assistant | A real chatbot |
| Week 2 Day 4 | Airline assistant | Tool calling with a database |
| Week 2 Day 5 | Assistant that draws and talks | Images, audio, `gr.Blocks` |

Week 1 Day 3 and some other days are video only, so they have no notebook. Their ideas are in the *Inside an LLM* station.

## The setup, explained

| Thing | What it does |
|---|---|
| **`uv`** | Installs Python packages, very fast. `uv sync` reads `pyproject.toml` and installs everything. |
| **`.venv`** | A folder with this project's own Python and packages, so projects don't break each other. |
| **Kernel** | The Python that runs your notebook. Always pick the `.venv` one. |
| **`.env`** | A text file with your secret keys. Git ignores it, so it never gets uploaded. |
| **`load_dotenv(override=True)`** | Reads `.env` into your program. `override=True` means the file wins over older values. |

```text
OPENAI_API_KEY=sk-proj-your-key-here
OLLAMA_BASE_URL=http://localhost:11434/v1
```

::: warn A key is like an ATM PIN
Anyone with your API key can spend your money. Never paste it in code, screenshots, videos or GitHub. If it leaks, delete it on the provider's website straight away and make a new one. Set a small monthly spending limit too.
:::

## The words you'll hear all the time

| Word | Simple meaning |
|---|---|
| **Prompt** | The text you send to the model |
| **Token** | A small piece of text, often part of a word. You pay per token. |
| **Inference** | Running a trained model to get an answer |
| **Frontier model** | One of the strongest models available, usually paid |
| **Open model** | A model you can download and run yourself, like Llama |
| **Context window** | The most tokens a model can handle in one call |
| **API** | A way for your code to ask another program to do something |

## How each station works

- **"Think of it like…"** explains an idea with everyday life.
- **"Not in the course"** (purple) adds something Ed hasn't covered yet but you need for real work.
- **"Things that broke"** shows real mistakes from my own notebooks.
- **Live demos** run in your browser. They use prepared answers, so they're free and need no key.
- **Code in the Extras line** was run against a pretend LLM server to check that it works.

::: quiz
? What does an LLM engineer mostly do?
- Train huge models from zero
+ Build software around models that already exist
- Design computer chips
> You choose the model, write prompts, add data and tools, then check quality and cost.
? Your notebook says "model not found" for `gpt-4.1-nano`. What's the likely reason?
- Your internet is slow
+ The model was switched off
- Your prompt is too long
> It was switched off on 23 October 2026. Change the model name.
? Where should your API key live?
- In the first notebook cell
- In the README
+ In the `.env` file
> `.env` stays on your computer because Git ignores it.
:::

::: remember
- LLM engineering = building software **around** a model.
- Old model names stop working. Keep the name in **one variable**.
- For tools with `gpt-6-luna`, add **`reasoning_effort="none"`**.
- Keys live in **`.env`**, never in code.
:::
