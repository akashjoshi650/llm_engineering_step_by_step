import logging
import time
from openai import OpenAI, APIConnectionError, APIStatusError, AuthenticationError, RateLimitError

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("llm")

# US dollars per 1 million tokens: (input, cached input, output). Checked 7 Dec 2026.
# Writing to the cache costs slightly more than normal input; this estimate leaves that out.
PRICES = {"gpt-6-luna": (0.10, 0.01, 0.50), "gpt-4.1-mini": (0.40, 0.10, 1.60)}

# The client already retries connection errors, 408, 409, 429 and 5xx, waiting longer each time.
def make_client(**kwargs):
    return OpenAI(timeout=30, max_retries=3, **kwargs)


def cost_usd(model, usage):
    if model not in PRICES:
        return 0.0                      # local model, or a price we don't know
    price_in, price_cached, price_out = PRICES[model]
    details = usage.prompt_tokens_details
    cached = (details.cached_tokens or 0) if details else 0
    fresh = usage.prompt_tokens - cached
    return (fresh * price_in + cached * price_cached + usage.completion_tokens * price_out) / 1_000_000


def ask(client, model, messages, **kwargs):
    start = time.perf_counter()
    try:
        response = client.chat.completions.create(model=model, messages=messages, **kwargs)
    except AuthenticationError:
        raise RuntimeError("Your API key is wrong or missing. Check .env") from None
    except RateLimitError:
        raise RuntimeError("Too many requests, or no credit left. Check billing, then try later") from None
    except APIConnectionError:
        raise RuntimeError("Could not reach the server. Is Ollama or the internet running?") from None
    except APIStatusError as e:
        raise RuntimeError(f"The API said {e.status_code}: {e.message}") from None

    choice = response.choices[0]
    seconds = time.perf_counter() - start
    log.info("%s | %.1fs | in %d out %d | $%.6f | %s", model, seconds, response.usage.prompt_tokens,
             response.usage.completion_tokens, cost_usd(model, response.usage), choice.finish_reason)
    if choice.finish_reason == "length":
        log.warning("The answer was cut off: raise the output limit or ask for less")
    return choice.message.content


def trim_history(messages, keep=10):
    """Keep the system message and the last `keep` messages, starting on a user turn."""
    system = [m for m in messages if m["role"] == "system"]
    recent = [m for m in messages if m["role"] != "system"][-keep:]
    while recent and recent[0]["role"] != "user":
        recent = recent[1:]
    return system + recent
