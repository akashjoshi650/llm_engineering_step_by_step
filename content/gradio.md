::: learn
- How to turn any Python function into a web page
- What a **callback** is
- What `yield` does, and the most common streaming mistake
- How to add a model dropdown and build the brochure app
:::

*Course: Week 2 Day 2.*

## 1. Your first UI

```python
import gradio as gr

def shout(text):
    return text.upper()

gr.Interface(fn=shout, inputs="textbox", outputs="textbox", flagging_mode="never").launch()
```

- **`fn=shout`** is the function to run. There are **no brackets**: you hand over the function, you don't call it.
- **`inputs`** and **`outputs`** say what to draw on each side.
- **`flagging_mode="never"`** hides the "Flag" button.
- **`launch()`** starts a small web server, usually at `http://127.0.0.1:7860`.

A function that someone else calls later is a **callback**. React's `onClick={handleClick}` is the same idea.

[[steps:You click Submit|In the browser >> Gradio server|Runs on your computer >> `shout("hello")`|Your function >> "HELLO"|Shown in the output box]]

## 2. Useful `launch` options

| Option | What it does | Careful |
|---|---|---|
| `inbrowser=True` | Opens a browser tab for you | |
| `share=True` | Gives a temporary public link through Gradio's servers | **Anyone with the link can use your app and spend your API credit** |
| `auth=("user", "password")` | Adds a login | Read the password from `.env`, don't write it in code |

## 3. Connect it to an LLM

```python
def message_gpt(prompt):
    messages = [{"role": "system", "content": system_message}, {"role": "user", "content": prompt}]
    response = openai.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content

view = gr.Interface(
    fn=message_gpt,
    title="GPT",
    inputs=[gr.Textbox(label="Your message:", lines=7)],
    outputs=[gr.Markdown(label="Response:")],
    examples=["Explain the Transformer architecture to a layperson"],
    flagging_mode="never"
)
view.launch()
```

Only the function changed. `gr.Markdown` shows headings and bold text properly, so tell the model to *"respond in markdown without code blocks"*.

The notebook changes the global variable `system_message` between cells. It's quick for experiments, but in a real app pass it as an argument.

## 4. Streaming with `yield`

A normal function uses `return`: one answer, then it's finished. A **generator** uses `yield`: it gives a value, pauses, and continues when asked for the next one.

```python
def count():
    yield 1
    yield 2
    yield 3

for number in count():
    print(number)
```

::: analogy Think of it like dosas at a canteen
`return` is waiting until all ten dosas are ready and carrying them out together. `yield` is serving each one as it leaves the pan.
:::

```python
def stream_gpt(prompt):
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
    ]
    stream = openai.chat.completions.create(model=MODEL, messages=messages, stream=True)
    result = ""
    for chunk in stream:
        result += chunk.choices[0].delta.content or ""
        yield result
```

::: warn Yield everything so far, not just the new piece
Gradio **replaces** the box with whatever you yield. If you yield only the new piece, the user sees one word flashing at a time. Yield the growing `result`.

:::

Try both and watch the box:

[[demo:yielding]]

## 5. Choose a model

```python
def stream_model(prompt, model):
    if model == "GPT":
        result = stream_gpt(prompt)
    elif model == "Claude":
        result = stream_claude(prompt)
    else:
        raise ValueError("Unknown model")
    yield from result
```

- **`yield from result`** passes along every value from another generator. It's short for `for x in result: yield x`.
- A function with `yield` anywhere inside is a generator, so `return result` would not work here.

```python
view = gr.Interface(
    fn=stream_model,
    inputs=[gr.Textbox(label="Your message:"), gr.Dropdown(["GPT", "Claude"], label="Select model", value="GPT")],
    outputs=[gr.Markdown(label="Response:")],
    flagging_mode="never"
)
```

**Inputs match arguments by order**: the textbox goes to `prompt`, the dropdown to `model`.

## 6. The brochure app

```python
def stream_brochure(company_name, url, model):
    yield ""
    prompt = f"Please generate a company brochure for {company_name}. Here is their landing page:\n"
    prompt += fetch_website_contents(url)
    yield from stream_model(prompt, model)
```

`yield ""` first clears the old brochure while the page downloads.

::: missing Add error messages people can understand
If the URL is wrong, the user just sees "Error". Show a real message:

```python
try:
    page = fetch_website_contents(url)
except requests.RequestException:
    raise gr.Error("I couldn't open that website. Check the address and try again.")
```

There's also a security point: this app makes **your server** open any address a stranger types, including private ones like `http://localhost`. That's called **SSRF**. Don't put it online without allowing only public `https` sites.
:::

::: quiz
? Why do we write `fn=shout` and not `fn=shout()`?
+ We hand over the function so Gradio can call it later
- It's a typing mistake
- `shout()` is slower
> With brackets, Python would run it immediately.
? In a Gradio streaming function, what should each `yield` send?
- Only the new piece
+ All the text so far
- The number of tokens
> Gradio replaces the output each time.
? What's the danger of `share=True`?
- It deletes your code
+ Anyone with the link can use your app and your API credit
- It makes the model worse
> Use `auth`, and close it when you're done.
:::

::: remember
- `gr.Interface(fn, inputs, outputs).launch()` = a web page for your function.
- Inputs go to arguments **in order**.
- `yield` the **whole text so far**; `yield from` passes on another generator.
- Gradio is for demos and internal tools. For a product, use FastAPI + React.
:::
