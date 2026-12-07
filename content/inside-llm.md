::: learn
- How an LLM writes: **one token at a time**
- What parameters, training and transformers are, without maths
- What **temperature** does, with a live demo
- Base, chat and reasoning models, and what LLMs are bad at
:::

*Course: the Week 1 theory videos (no notebook), plus extra explanation.*

## 1. It predicts the next token

An LLM does one thing: given some text, it works out **how likely each possible next token is**. One is picked, added to the text, and the whole thing runs again.

[[steps:"The sky is"|Text so far >> Model|Scores every possible next token >> Pick one|"blue" >> "The sky is blue"|Feed it back in and repeat]]

That's why answers appear word by word in ChatGPT. It's not an animation: the text is being made as you watch.

::: analogy Think of it like your phone keyboard
Your keyboard suggests the next word from your last few. An LLM does the same, but it looks at thousands of words before choosing and has learned from a huge part of the internet.
:::

## 2. Parameters and training

- **Parameters** (or weights) are the numbers inside the model. Llama 3.2, the one you run, has about **3 billion**. The biggest models are believed to have over a trillion.
- **Training** shows the model a huge amount of text, hides the next token, lets it guess, and nudges the numbers so the next guess is better. It repeats this trillions of times.
- After training, the numbers are **frozen**. Chatting with a model doesn't teach it anything.
- The **training cut-off** is the date its knowledge ends. It doesn't know today's date unless you tell it.

You've built a neural network from scratch, so this will look familiar: forward pass, loss, backpropagation. An LLM is that idea at a giant scale.

## 3. The transformer and attention

A **transformer** is the network design behind today's LLMs. Its key trick is **attention**: every token looks back at the earlier tokens and decides which ones matter.

> The **trophy** didn't fit in the **suitcase** because **it** was too big.

What's "it"? Attention lets "it" look strongly at "trophy". Older designs like LSTMs read in order and slowly forgot. Attention can look straight back at any earlier word, and the work runs in parallel on GPUs.

| Step | What happens |
|---|---|
| 1. Tokenize | Text becomes token numbers |
| 2. Embed | Each number becomes a long list of numbers that captures meaning |
| 3. Attention layers | Tokens share information, layer after layer |
| 4. Output | A score for every token in the vocabulary |
| 5. Sample | One token is chosen |

## 4. Temperature: how adventurous the pick is

The model gives a probability to each token. **Temperature** changes how those probabilities are used.

[[demo:temperature]]

| Temperature | Effect | Good for |
|---|---|---|
| **0** | Takes the most likely token almost every time | Extracting data, code, classification |
| **About 0.7 to 1** | Natural variety | Chat, emails |
| **Above 1** | Surprising, sometimes nonsense | Brainstorming, with care |

::: warn Some new models don't let you set it
Many reasoning models reject or ignore `temperature`. Newer Claude models return a **400 error** for values below 1. If you get that error, remove the setting. Also, temperature 0 makes answers *steadier*, not *truer*, and not always identical.
:::

## 5. Three kinds of model

| Kind | What it does | Example use |
|---|---|---|
| **Base** | Only continues text | A starting point for fine-tuning (Weeks 6 and 7) |
| **Chat / instruct** | Trained further to follow instructions | Most apps |
| **Reasoning** | Writes hidden thinking before it answers | Maths, hard code, planning |

Two ways to get better answers have names you'll hear in Week 2:

- **Training-time scaling:** make the model bigger or train it more.
- **Inference-time scaling:** let it think longer when you ask. That's `reasoning_effort`. It costs more and takes longer.

## 6. What LLMs are bad at

| Weak spot | Why | What you do |
|---|---|---|
| Recent facts | Knowledge ends at the cut-off | Put facts in the prompt, or add a search tool |
| Your private data | It never saw it | RAG (Week 5) or tools |
| Exact arithmetic | It predicts digits, it doesn't calculate | Give it a calculator tool |
| Counting letters | It sees tokens, not letters | Use normal code |
| Knowing it's wrong | It always writes something likely | Check with code, tests or a person |

## 7. Choosing a model

1. **Start cheap.** Try a small model first. Move up only if it fails your tests.
2. **Is the data private?** Then run an open model yourself.
3. **Is it a hard thinking task?** Use a reasoning model.
4. **How fast must it be?** Users notice waits of more than a second or two.
5. **How long is the input?** Check the context window.

::: quiz
? How does an LLM write a paragraph?
- It finds one in a database
+ It predicts one token, adds it, and repeats
- It writes the last sentence first
> One token at a time, always using everything so far.
? Does the model learn from your chats as you talk?
- Yes, instantly
+ No, its weights are frozen
> It seems to remember because the earlier messages are sent again. That's the next station.
? Which temperature suits pulling a date out of an invoice?
+ 0
- 1
- 1.8
> You want the most likely, steady answer.
:::

::: remember
- An LLM is a **next-token predictor**.
- Weights are **frozen** after training, and knowledge has a **cut-off date**.
- **Attention** lets each token look back at every earlier token.
- Temperature: low = steady, high = varied. It doesn't control truth.
:::
