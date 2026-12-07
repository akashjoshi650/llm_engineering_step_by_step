::: learn
- Why JSON mode isn't enough
- How **Pydantic** + `parse()` gives you real Python objects
- How to design a good schema
- What to do with models that don't support it
:::

*Extra station. The course reaches this in Week 5, but every real project needs it early.*

## 1. The problem

In the brochure project we asked nicely for JSON and hoped. It can go wrong in many ways:

| The model returns | What happens |
|---|---|
| `Sure! Here's the JSON: {...}` | `json.loads` crashes |
| `{"urls": [...]}` | `KeyError: 'links'` |
| `{"links": "none"}` | Your loop goes through letters |
| `{"price": "about 500"}` | Maths fails later |

JSON mode fixes only the first. **Structured Outputs** fixes the shape: the model is only *able* to write tokens that match your schema.

## 2. Pydantic + `parse`

You know Pydantic from FastAPI. It's the same idea: there it checks what a **client** sends, here it shapes what a **model** sends.

[[code:structured.py]]

- **`LinkList`** describes the shape: a list of `Link` objects.
- **`Literal[...]`** allows only these words, so no surprise categories.
- **`Field(description=...)`** is a small instruction for that field.
- **`chat.completions.parse`** replaces `create`. It sends the schema and turns the reply into a `LinkList`.
- **`message.parsed`** is the object: `result.links[0].url`, with autocomplete. No `json.loads`.
- **`refusal`** is filled if the model declines for safety reasons.

[[steps:Pydantic class|The shape you want >> JSON Schema|Made for you >> Model|Can only write matching JSON >> `message.parsed`|A real Python object]]

::: analogy Think of it like a railway form
Asking for JSON in the prompt is like saying *"write me a letter with your travel details"*. Structured Outputs hands over a **printed form** with boxes: train number, date, class. Nothing can be written outside the boxes. But someone can still write the **wrong date** in the date box.
:::

## 3. Right shape doesn't mean right facts

The URL will be text, but it may not exist. Check facts with code:

```python
good = [link for link in result.links if link.url.startswith("https://")]
```

Pydantic can also do sums for you, for example checking that the item prices add up to the invoice total. If a check fails, you can send the error back to the model and ask once more.

## 4. Designing a schema

- **Allow "unknown".** Use `price: float | None`. If a number is required, the model will invent one.
- **Use `Literal`** for fixed choices, and include `"other"`.
- **Put reasoning first.** With a non-reasoning model, a `reason: str` field *before* `answer` helps, because it writes the reason before deciding.
- **Keep it small.** Two simple calls beat one giant schema.

```python
class Invoice(BaseModel):
    vendor: str
    total: float | None = Field(description="Grand total. Null if it is not written on the invoice.")
    currency: Literal["INR", "USD", "EUR", "other"]
```

## 5. Who supports it?

| Where | How |
|---|---|
| OpenAI | `chat.completions.parse(..., response_format=MyModel)` |
| Ollama | The same code works with recent versions, as in the file above |
| Claude | `json_schema` works through the compatible endpoint; the `anthropic` library has its own version |
| Anything else | Ask for JSON, then check it with `MyModel.model_validate_json(text)` and retry if it fails |

::: key Use it in NextRole.ai
A job match is perfect for this: `score: int`, `matching_skills: list[str]`, `missing_skills: list[str]`, `reason: str`. Your React page then always gets the same fields.
:::

::: quiz
? What does Structured Outputs guarantee?
- True facts
+ The shape: your fields and types
- Lower cost
> Facts still need checking.
? Why make `total` a `float | None`?
+ So the model can say "missing" instead of inventing a number
- It's faster
- Pydantic needs it
> Give the model an honest way out.
? What does `message.parsed` contain?
- A JSON string
+ A Pydantic object
- The token count
> You can use `.links` straight away.
:::

::: remember
- JSON mode = valid JSON. **Structured Outputs = your exact shape.**
- Write a Pydantic class and call **`parse`**.
- Use `Literal` for choices and `| None` for missing values.
- Right shape ≠ right facts. Check with code.
:::
