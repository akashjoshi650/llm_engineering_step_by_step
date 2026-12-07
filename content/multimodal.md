::: learn
- How to make images and speech from code, with models that still work
- What **base64** is
- How `gr.Blocks` lets you design your own layout
- How the full airline assistant fits together, and two small bugs in it
:::

*Course: Week 2 Day 5.*

**Multimodal** means more than text: images and sound too. FlightAI will now talk, and draw a picture of the city you ask about.

## 1. Make an image

```python
import base64
from io import BytesIO
from PIL import Image

def artist(city):
    image_response = openai.images.generate(
        model="gpt-image-2.6-flare",
        prompt=f"An image representing a vacation in {city}, showing tourist spots and everything unique about {city}, in a vibrant pop-art style",
        size="1024x1024",
        quality="low",
        n=1,
    )
    image_base64 = image_response.data[0].b64_json
    image_data = base64.b64decode(image_base64)
    return Image.open(BytesIO(image_data))
```

The notebook's `gpt-image-1-mini` was switched off on 1 December 2026, so this uses its replacement. I also added `quality="low"` to keep the price down.

- **Base64** writes a file as plain letters and numbers, so a picture can travel inside JSON.
- **`b64decode`** turns it back into real image bytes.
- **`BytesIO`** lets those bytes act like an open file, so nothing is saved to disk.
- **`Image.open`** gives a picture Gradio can show.

::: warn Images cost far more than text
One low-quality 1024×1024 image costs roughly 2 to 3 US cents. That's the price of hundreds of short text replies from `gpt-6-luna`. Test with the `artist` line switched off.
:::

## 2. Make it speak

```python
def talker(message):
    response = openai.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="onyx",
        input=message
    )
    return response.content
```

This works only **until 6 January 2027**. OpenAI suggests a realtime model instead, and that one doesn't work with this simple call.

::: missing A free voice that nobody can switch off
`pyttsx3` uses the voices already in Windows. Install it with `uv add pyttsx3`:

```python
import pyttsx3

def talker(message):
    engine = pyttsx3.init()
    engine.save_to_file(message, "reply.wav")
    engine.runAndWait()
    return "reply.wav"
```

It returns a file name instead of bytes, and `gr.Audio` accepts both. It sounds robotic. You already use Chatterbox in your dubbing skill, and that would sound much better here.
:::

## 3. The three kinds of Gradio UI

| Kind | Use it for |
|---|---|
| `gr.Interface` | One function: inputs → outputs |
| `gr.ChatInterface` | A standard chatbot |
| `gr.Blocks` | Your own layout and your own events |

`ChatInterface` can't show a picture and play sound next to the chat, so we need `Blocks`.

## 4. The layout

```python
with gr.Blocks() as ui:
    with gr.Row():
        chatbot = gr.Chatbot(height=500, type="messages")
        image_output = gr.Image(height=500, interactive=False)
    with gr.Row():
        audio_output = gr.Audio(autoplay=True)
    with gr.Row():
        message = gr.Textbox(label="Chat with our AI Assistant:")

    message.submit(
        put_message_in_chatbot, inputs=[message, chatbot], outputs=[message, chatbot]
    ).then(
        chat, inputs=chatbot, outputs=[chatbot, audio_output, image_output]
    )

ui.launch(inbrowser=True)
```

- **`with gr.Row():`** puts things side by side. Everything indented under it is in that row.
- **`message.submit(...)`** runs when the user presses Enter.
- **`.then(...)`** runs the next function after the first one finishes.

### Why two steps?

```python
def put_message_in_chatbot(message, history):
    return "", history + [{"role": "user", "content": message}]
```

This quick function empties the textbox (`""`) and shows the user's message **immediately**. Then the slow `chat` function runs. With one function, the user would stare at a frozen screen.

[[steps:Press Enter|Event: submit >> Step 1, instant|Clear the box, show the message >> Step 2, slow|LLM → tool → LLM → voice → image >> Screen updates|Chat, audio and picture]]

## 5. The chat function

```python
def chat(history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history
    response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools, reasoning_effort="none")
    cities = []
    image = None

    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        responses, new_cities = handle_tool_calls_and_return_cities(message)
        cities += new_cities
        messages.append(message)
        messages.extend(responses)
        response = openai.chat.completions.create(model=MODEL, messages=messages, tools=tools, reasoning_effort="none")

    reply = response.choices[0].message.content
    history += [{"role": "assistant", "content": reply}]
    voice = talker(reply)
    if cities:
        image = artist(cities[0])
    return history, voice, image
```

- It takes only **`history`**, because step 1 already added the new message to it.
- It returns **three values**, in the same order as `outputs=[chatbot, audio_output, image_output]`.
- The picture is made only if a city came up in a tool call.

::: broke Two small bugs in the notebook version
**1. The city list gets replaced.** The notebook writes `responses, cities = ...` inside the loop, so a second round of tools wipes out the first city. I used `cities += new_cities`.

**2. Everything waits for the picture.** The text is ready after a second or two, but the user sees nothing until the image is finished. Fix: make `chat` a generator and show things as they're ready.

```python
    yield history, None, None
    voice = talker(reply)
    yield history, voice, None
    if cities:
        yield history, voice, artist(cities[0])
```
:::

## 6. Other kinds of input

::: missing Letting the model see a picture
The course makes images. Companies more often need the model to **read** them: bills, forms, screenshots. The `content` becomes a list:

```python
with open("bill.jpg", "rb") as f:
    picture = base64.b64encode(f.read()).decode()

messages = [{"role": "user", "content": [
    {"type": "text", "text": "What is the total on this bill?"},
    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{picture}"}}
]}]
```

For speech **input**, your local Whisper setup works well and is free.
:::

## 7. What you've built

Text + memory + a tool + a database + voice + images + a web UI. That's a real AI assistant, and the base for the agents in Week 8. To make it portfolio-ready, change the airline to your own idea and put a 60-second demo video in the README.

::: quiz
? What is base64 for?
- Making images smaller
+ Writing a file as text so it can travel inside JSON
- Encrypting secrets
> It actually makes the data about a third bigger, and it isn't secret.
? Why is there a small function before `chat`?
+ To show the user's message at once, before the slow part
- To check the password
- To save money
> It makes the app feel quick.
? Which Gradio tool gives you full control of the layout?
- `gr.Interface`
- `gr.ChatInterface`
+ `gr.Blocks`
> Rows, columns and your own events.
:::

::: remember
- Images arrive as **base64**: decode → `BytesIO` → `Image.open`.
- Use `gpt-image-2.6-flare` now. The OpenAI voice call ends on **6 January 2027**.
- **`gr.Blocks`** + `.submit().then()` = your own app.
- Show text first, then voice, then the picture.
:::
