::: learn
- Why a product needs a backend between the browser and the LLM
- How to build a streaming `/chat` endpoint with FastAPI
- How to read the stream in React
- What else is needed before real users arrive
:::

*Extra station. It joins this course with my FastAPI and React notes.*

## 1. Why not just Gradio?

Gradio is great for demos. A product needs your own design, logins, a database and many users. The usual shape is:

[[steps:React|The chat page >> FastAPI|Key, rules, login, limits >> LLM|OpenAI or Ollama >> FastAPI → React|Text streams back, piece by piece]]

::: warn Never call the LLM straight from React
Everything in the browser is visible: press F12 and anyone can read your API key. **The key and the system prompt stay on the server.**
:::

## 2. The backend

[[code:chat_api.py]]

Piece by piece:

- **`AsyncOpenAI`**: while one user's answer is being written, the server can look after others.
- **`os.getenv("LLM_BASE_URL", ...)`**: Ollama by default. For OpenAI, set three variables and leave the code alone.
- **`Literal["user", "assistant"]`**: the browser **can't send a `system` message**. Anyone who tries gets a 422 error. Without this, a visitor could rewrite your bot's rules.
- **`max_length`**: limits the size of each message and the number of messages, so nobody can send a whole book on your bill.
- **`pieces()`** is an async generator. It yields **only the new text**, because the browser adds the pieces together. This is the opposite of Gradio!
- **`StreamingResponse`** sends each piece as soon as it exists.
- **Why `except` inside the generator?** Once streaming starts, the 200 status has already been sent, so a late error can only be shown as text.

Run it, with the packages installed (`uv add fastapi uvicorn openai`):

```bash
uvicorn chat_api:app --reload
```

## 3. The React side

```jsx
async function send(messages, onText) {
  const res = await fetch("http://127.0.0.1:8000/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages }),
  });
  if (!res.ok) throw new Error(`Server said ${res.status}`);

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let text = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    text += decoder.decode(value, { stream: true });
    onText(text);
  }
  return text;
}
```

- **`getReader()`** reads the reply bit by bit instead of waiting for the end.
- **`TextDecoder`** turns bytes into text. `{ stream: true }` handles a Hindi letter or emoji that gets split between two pieces.
- **`onText(text)`** updates your state, so the bubble grows.

```jsx
const history = [...messages, { role: "user", content: input }];
setMessages([...history, { role: "assistant", content: "" }]);

await send(history.slice(-19), (text) =>
  setMessages([...history, { role: "assistant", content: text }])
);
```

`slice(-19)` stays under the server's limit of 20 messages.

## 4. Before real users

| Need | Why | How |
|---|---|---|
| **Login** | Know who is using it | JWT, from your FastAPI notes |
| **Rate limit per user** | One person can't spend all your credit | `slowapi`, or a counter in Redis |
| **Save chats** | Users expect to find them again | PostgreSQL table: chat, role, content, time |
| **History from your database** | A user can fake old `assistant` messages sent from the browser | Accept only the new message and load the rest yourself |
| **Logging** | Find problems and costs | The `ask` function idea, or Langfuse |
| **A Stop button** | Saves money on unwanted answers | `AbortController` in React |

::: key A portfolio project in one weekend
FastAPI streaming + React chat + one tool + an eval script + Docker. That shows almost everything in an AI engineer job advert. NextRole.ai is the right home for it: *"Ask about this job"*, with a tool that reads the user's saved profile.
:::

::: quiz
? Why shouldn't React call OpenAI directly?
- It's too slow
+ Anyone could read the API key in the browser
- React can't use fetch
> Keep keys on the server.
? Why does the server refuse `role: "system"` from the browser?
+ So visitors can't change the bot's rules
- It saves tokens
- FastAPI doesn't support it
> Only your server writes the system message.
? What should each `yield` send in the FastAPI version?
+ Only the new piece
- All the text so far
> Here the browser joins the pieces. In Gradio it's the other way round.
:::

::: remember
- Browser → **your server** → LLM. Keys and system prompt stay on the server.
- **`StreamingResponse`** + an async generator = a live typing effect.
- FastAPI: yield the **new piece**. Gradio: yield **everything so far**.
- Add login, limits, logging and saved history before launch.
:::
