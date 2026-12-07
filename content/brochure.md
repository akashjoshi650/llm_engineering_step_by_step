::: learn
- How to chain **two LLM calls**: one picks links, one writes
- How to get **JSON** back from a model, and what can go wrong
- What **one-shot prompting** is
- How **streaming** gives the typewriter effect
- A hidden limit that throws away most of your data
:::

*Course: Week 1 Day 5.*

## 1. The plan

Give it a company name and website, get a brochure for customers, investors and job seekers.

[[steps:Links|Scrape every link on the home page >> LLM call 1|Choose the useful ones, reply in JSON >> Scraper|Download those pages >> LLM call 2|Write the brochure, streamed]]

**Why use an LLM to pick links?** `/about`, `/our-story` and `/who-we-are` mean the same thing. Writing `if` rules for every website is hopeless, but a model understands them.

## 2. Call 1: choose the links, in JSON

```python
link_system_prompt = """
You are provided with a list of links found on a webpage.
You are able to decide which of the links would be most relevant to include in a brochure about the company,
such as links to an About page, or a Company page, or Careers/Jobs pages.
You should respond in JSON as in this example:

{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""
```

Showing one example of the answer you want is **one-shot prompting**. No example is zero-shot. Several is few-shot.

```python
def select_relevant_links(url):
    response = openai.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": get_links_user_prompt(url)}
        ],
        response_format={"type": "json_object"}
    )
    result = response.choices[0].message.content
    return json.loads(result)
```

- **`response_format={"type": "json_object"}`** (JSON mode) makes the model return valid JSON.
- The reply is still a **string**. **`json.loads`** turns it into a Python dict.
- The word "JSON" must appear in your prompt, or OpenAI returns an error.

See what your code does with five different replies:

[[demo:json]]

::: warn JSON mode only promises valid JSON
It doesn't promise **your keys**. The model could return `{"urls": [...]}`, and `links["links"]` would crash with a `KeyError`. The *Structured outputs* station fixes this. Also, Claude's OpenAI-compatible endpoint rejects `json_object` with a 400 error.
:::

## 3. Join the pages together

```python
def fetch_page_and_all_relevant_links(url):
    contents = fetch_website_contents(url)
    relevant_links = select_relevant_links(url)
    result = f"## Landing Page:\n\n{contents}\n## Relevant Links:\n"
    for link in relevant_links['links']:
        result += f"\n\n### Link: {link['type']}\n"
        result += fetch_website_contents(link["url"])
    return result
```

It builds one long text with markdown headings, so the model can tell where each page starts.

::: broke Most of the pages never reach the model
The next function ends with:

```python
user_prompt = user_prompt[:5_000]   # Truncate if more than 5,000 characters
```

Each page gives up to 2,000 characters, so the home page and one or two links fill the 5,000. **Any pages after that are cut off completely**, with no error. If the careers page is fourth, the brochure won't mention jobs.

**Fix:** today's models have huge windows, so raise the limit to about `20_000`, or give every page an equal share. Print `len(user_prompt)` before cutting so you can see it.
:::

## 4. Call 2: write the brochure

```python
brochure_system_prompt = """
You are an assistant that analyzes the contents of several relevant pages from a company website
and creates a short brochure about the company for prospective customers, investors and recruits.
Respond in markdown without code blocks.
Include details of company culture, customers and careers/jobs if you have the information.
"""
```

*"if you have the information"* is important. Without it, the model may invent a company culture. Add *"humorous, entertaining, witty"* and the tone changes, with no code change.

## 5. Streaming

Without streaming you wait for the whole answer. With it, you show pieces as they arrive. The total time is the same, but it feels much faster.

```python
stream = openai.chat.completions.create(model=MODEL, messages=messages, stream=True)

response = ""
display_handle = display(Markdown(""), display_id=True)
for chunk in stream:
    response += chunk.choices[0].delta.content or ''
    update_display(Markdown(response), display_id=display_handle.display_id)
```

- **`stream=True`** returns something you can loop over.
- **`delta.content`** holds only the **new** piece. Without streaming it's `message.content`.
- **`or ''`**: the last chunk has `None`, and adding `None` to text crashes.
- **`response +=`** collects the pieces, and **`update_display`** redraws the same cell.

Watch the variables change:

[[demo:streaming]]

::: broke My "Ollama version" was still using OpenAI
In my exercise I made an `ollama` client and wrote `create_brochure` with it. But the last line called **`stream_brochure`**, which still used `openai` and `gpt-4.1-mini`. The printed line *"by calling gpt-5-nano"* was the clue. If you think you're running free, check which **client** each function uses.
:::

::: key This is your first agent-style workflow
One call's output becomes the next call's input. This is **prompt chaining**. Small, clear steps are easier to test and fix than one giant prompt.
:::

::: quiz
? What does `response_format={"type": "json_object"}` guarantee?
+ The reply is valid JSON
- The reply has exactly the keys you want
- The reply is true
> For exact keys, use Structured Outputs.
? Why do we write `delta.content or ''`?
- To make it faster
+ The last chunk's content is `None`
- To remove spaces
> `None` + text gives a TypeError.
? Does streaming make the full answer finish sooner?
- Yes, twice as fast
+ No, but the first words appear sooner
> It improves how fast it feels.
:::

::: remember
- **Chain** small LLM calls: choose links, then write.
- **One-shot** = show one example of the output.
- JSON mode gives a **string** of valid JSON. Use `json.loads`.
- Cutting text with `[:5_000]` loses data **silently**.
- Streaming: `stream=True`, loop, `delta.content or ''`.
:::
