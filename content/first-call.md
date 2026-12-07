::: learn
- How to send your first message to an LLM, line by line
- What **system**, **user** and **assistant** messages are
- How the website summarizer works
- Why my own Day 1 exercise gave a **made-up** answer, and how to fix it
:::

*Course: Week 1 Day 1.*

## 1. The smallest LLM program

```python
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)
openai = OpenAI()
MODEL = "gpt-6-luna"

messages = [{"role": "user", "content": "Hello! This is my first message."}]
response = openai.chat.completions.create(model=MODEL, messages=messages)
print(response.choices[0].message.content)
```

- **`load_dotenv(override=True)`** puts the key from `.env` into your program's environment.
- **`OpenAI()`** makes a **client**: an object that knows how to talk to OpenAI. It finds `OPENAI_API_KEY` by itself.
- **`messages`** is the conversation: a **list** of **dictionaries**. Each has a `role` (who is speaking) and `content` (what they said).
- **`chat.completions.create(...)`** sends it and waits. The name means *"here's a chat, please complete it"*.
- **`response.choices[0].message.content`** is the answer text.

### Why such a long path to the answer?

| Part | Meaning |
|---|---|
| `response` | The whole reply, including token counts |
| `.choices` | A list, because you can ask for several answers with `n=3` |
| `[0]` | The first answer. Usually there's only one. |
| `.message` | The assistant's message, with a role and content |
| `.content` | The text itself |

## 2. The three roles

| Role | Who | Used for |
|---|---|---|
| **`system`** | You, the developer | The job, tone and rules. The user doesn't see it. |
| **`user`** | The person asking | The question, plus any data |
| **`assistant`** | The model | Its earlier replies, when you send the history back |

::: analogy Think of it like a film set
The **system** message is the director talking to the actor before the camera starts: *"You're a grumpy shopkeeper, keep it short."* The **user** message is the other actor's line. The **assistant** message is what our actor says. The audience only hears the last two.
:::

Pick a director's note and see how the same question gets a different answer. The first one is from my own notebook.

[[demo:roles]]

## 3. The website summarizer

[[steps:URL|`https://…` >> Scraper|Downloads the page and keeps only the text >> Prompt|System: how to summarize. User: the page text >> LLM|Writes the summary >> Screen|Shown as markdown]]

**Step 1: get the page text.** The course gives you `scraper.py`:

```python
def fetch_website_contents(url):
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.string if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return (title + "\n\n" + text)[:2_000]
```

- **`requests.get`** downloads the HTML. **`headers`** makes the request look like a normal browser, because some sites block scripts.
- **`BeautifulSoup`** turns messy HTML into something you can search.
- **`decompose()`** deletes tags that aren't reading text.
- **`[:2_000]`** keeps only the first 2,000 characters. `2_000` is just `2000`, easier to read.

**Step 2: build the messages.**

```python
system_prompt = """
You are a snarky assistant that analyzes the contents of a website,
and provides a short, snarky, humorous summary, ignoring text that might be navigation related.
Respond in markdown. Do not wrap the markdown in a code block.
"""

user_prompt_prefix = """
Here are the contents of a website.
Provide a short summary of this website.
"""

def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website}
    ]
```

**Step 3: call the model and show the result.**

```python
def summarize(url):
    website = fetch_website_contents(url)
    response = openai.chat.completions.create(model=MODEL, messages=messages_for(website))
    return response.choices[0].message.content

display(Markdown(summarize("https://edwarddonner.com")))
```

`display(Markdown(...))` makes the notebook draw real headings and bullets.

::: broke The model "summarized" a page it never saw
In my Day 1 exercise I wrote:

```python
messages_for("https://en.wikipedia.org/wiki/Blindfold_Me")
```

That sends the **link as text**. Nobody downloaded the page, and the model can't open links in a plain API call. It still replied confidently, with a release year and a producer, plus *"No recent news on the page"*. It had never seen the page: it guessed from the words in the URL and from training.

**Fix:** download first, then send the text.

```python
page = fetch_website_contents("https://en.wikipedia.org/wiki/Blindfold_Me")
messages_for(page)
```

I also wrote a new `user_prompt` but the function still used the old `user_prompt_prefix`. Notebooks remember old variables, so this gave no error. My Day 2 version (`get_website_text`) fetches the page properly.
:::

::: key Hallucination
When a model states something false or invented as if it were true, that's a **hallucination**. It isn't lying: it always produces likely-sounding text. To reduce it, **give it the facts** and tell it to say "I don't know" when they're missing.
:::

## 4. When scraping fails

| Problem | Why | What to do |
|---|---|---|
| Almost empty text | The site is built by JavaScript (React apps), and `requests` doesn't run JavaScript | Use Playwright or Selenium, which open a real browser |
| `403 Forbidden` | The site blocks bots | Choose another site, or use its official API |
| Summary misses things | Only 2,000 characters were kept | Raise the limit and watch the cost |

::: missing Make the request safer
The course scraper has no timeout, so one slow site can hang your program forever, and an error page gets summarized as if it were the article. Add both protections, as I did on Day 2:

```python
response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()
```

`timeout=10` stops waiting if the site sends nothing for 10 seconds. `raise_for_status()` raises an error for replies like 404 or 500.
:::

::: try Practice
Write an email subject-line maker: the system prompt says *"Suggest one subject line, at most 8 words"*, and the user message is the email text.
:::

::: quiz
? You send only a URL as the user message. What happens?
- The model opens the page and reads it
+ The model guesses from the URL text and its training
- You always get an error
> A plain chat call can't browse. Your code must fetch the page.
? Which message sets the tone and rules?
+ `system`
- `user`
- `assistant`
> The system message is the director's note.
? Why is there a `[0]` in `response.choices[0]`?
- It means "no error"
+ `choices` is a list and we want the first answer
- It's the number of tokens
> You could ask for more than one answer, so the API always returns a list.
:::

::: remember
- `messages` is a **list of dicts** with `role` and `content`.
- The answer is in **`response.choices[0].message.content`**.
- **Fetch the page yourself.** Sending a link is not sending the page.
- A confident answer can still be invented.
:::
