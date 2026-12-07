from typing import Literal
from openai import OpenAI
from pydantic import BaseModel, Field


class Link(BaseModel):
    type: Literal["about", "careers", "products", "other"]
    url: str = Field(description="Full URL, starting with https://")


class LinkList(BaseModel):
    links: list[Link]


def pick_links(client, model, page_url, raw_links):
    response = client.chat.completions.parse(
        model=model,
        messages=[
            {"role": "system", "content": "Choose the links that belong in a company brochure."},
            {"role": "user", "content": f"Page: {page_url}\nLinks:\n" + "\n".join(raw_links)},
        ],
        response_format=LinkList,
    )
    message = response.choices[0].message
    if message.refusal:
        raise ValueError(f"Model refused: {message.refusal}")
    return message.parsed


if __name__ == "__main__":
    ollama = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    result = pick_links(ollama, "llama3.2", "https://edwarddonner.com", ["/about-me-and-about-nebula/", "/posts/", "/curriculum/"])
    for link in result.links:
        print(link.type, link.url)
