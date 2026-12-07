::: learn
- A simple recipe for a good prompt
- Zero-shot, one-shot and few-shot, with examples
- Every setting you can pass in an API call
- How to fix a prompt that isn't working
:::

*Extra station. The course teaches prompting a little at a time; here it is in one place.*

## 1. A recipe for a prompt

| Part | Question it answers | Example |
|---|---|---|
| **Role** | Who are you? | You are a support agent for FlightAI. |
| **Task** | What should you do? | Sort this message into one category. |
| **Context** | What do you need to know? | Categories: booking, refund, baggage, other. |
| **Rules** | What are the limits? | If two fit, choose the more urgent one. |
| **Format** | What should the answer look like? | Reply with the category name only. |
| **Example** | Can you show me? | "My bag is lost" → baggage |

You don't need all six every time.

**Weak:** `Summarize this.`

**Strong:**

```text
You write summaries for a busy manager.
Summarize the meeting notes between the <notes> tags.

Rules:
- At most 3 bullet points, each under 15 words.
- Put decisions first, then tasks with the person's name.
- If there is no decision, write "No decision made".

<notes>
...
</notes>
```

## 2. Four tricks that work

**Mark your data with tags.** `<notes>...</notes>` shows where your instructions stop and the data starts.

**Say what to do, not only what to avoid.** *"Write in short sentences"* works better than *"don't be long"*.

**Give a way out.** *"If the answer isn't in the text, say: I don't know."* This is the simplest protection against made-up answers.

**Explain why.** *"Keep it under 160 characters, because it's sent as an SMS"* helps the model make good choices in cases you didn't think of.

## 3. Zero, one and few-shot

| Name | Examples given | Use when |
|---|---|---|
| **Zero-shot** | None | The task is common and clear |
| **One-shot** | One | You want a special format |
| **Few-shot** | 3 to 5 | The task is subtle, or results vary |

You can give examples as a fake conversation. The model copies the pattern:

```python
messages = [
    {"role": "system", "content": "Sort the message: booking, refund, baggage or other. One word."},
    {"role": "user", "content": "My suitcase never arrived"},
    {"role": "assistant", "content": "baggage"},
    {"role": "user", "content": "I want my money back for flight AI203"},
    {"role": "assistant", "content": "refund"},
    {"role": "user", "content": "Can I add one more person to my trip?"}
]
```

Choose **different** kinds of examples, including a tricky one. If they're all "baggage", the model leans towards "baggage".

## 4. Step-by-step thinking

Asking a **normal** model to *"think step by step, then give the answer"* helps with logic, because it writes its working before the answer. This is called **chain of thought**.

**Reasoning models already do this by themselves.** Don't ask for it; set `reasoning_effort` instead.

## 5. The settings in an API call

| Setting | What it does | Tip |
|---|---|---|
| `temperature` | Randomness | 0 for facts and code. Remove it if the model rejects it. |
| `top_p` | Picks only from the most likely tokens | Change this **or** temperature, not both |
| `max_completion_tokens` | The most tokens it may write | Too low gives a cut-off answer. Hidden thinking counts too! |
| `max_tokens` | Older name for the same limit | Still used by Ollama and Claude |
| `reasoning_effort` | How long it thinks | `"none"` for simple tasks |
| `stop` | Stops when it writes this text | Not on every model |
| `n` | How many answers | Costs `n` times the output |
| `stream` | Sends pieces as they're made | For anything a person reads live |
| `seed` | Tries to repeat the same answer | Not guaranteed |

::: warn An empty answer with no error?
With a reasoning model and a low `max_completion_tokens`, all the tokens can go on hidden thinking, leaving an empty `content` and `finish_reason: "length"`. Raise the limit or lower the effort.
:::

## 6. When a prompt doesn't work

1. **Print the exact messages you send.** The bug is often there: an old variable, an empty page, or a URL instead of text, as in my Day 1 exercise.
2. **Ask: could a clever new colleague do this from my text alone?** If not, add what's missing.
3. **Add an example** of the answer you want.
4. **Split the task** into two calls.
5. **Change one thing at a time** and run the same test questions.
6. **Try a stronger model.** If it works there, your prompt is fine and the small model is the limit.

::: tip Keep prompts in files, with Git
In real projects, a prompt is code. Save it in a file, commit changes, and write down why you changed it.
:::

::: quiz
? What's the simplest way to reduce made-up answers?
- Use capital letters
+ Give the facts, and allow "I don't know"
- Set temperature to 2
> A model with facts and a way out invents less.
? Few-shot means…
- Asking a few times
+ Giving a few examples in the prompt
- Using a small model
> Usually 3 to 5 different examples.
? You get an empty answer and `finish_reason: "length"` from a reasoning model. Why?
+ Hidden thinking used up the token limit
- The API key is wrong
- The prompt was in English
> Raise the limit or lower the effort.
:::

::: remember
- Role, task, context, rules, format, example.
- Use tags around data, and give the model a way out.
- Reasoning models: set `reasoning_effort`, don't write "think step by step".
- Debug by **printing the messages** first.
:::
