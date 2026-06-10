from tavily import TavilyClient
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
import time

load_dotenv()


RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
RETRYABLE_NETWORK_ERROR_CODES = {10053, 10054, 10060}
RETRYABLE_NETWORK_MESSAGES = [
    "winerror 10053",
    "winerror 10054",
    "winerror 10060",
    "connection aborted",
    "connection reset",
    "connection refused",
    "connection timed out",
    "remote end closed connection",
    "temporarily unavailable",
    "timeout",
    "timed out",
]
DEFAULT_GEMINI_MODELS = [
    "gemini-3.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]


def get_gemini_models():

    configured_models = os.getenv("GEMINI_MODELS")

    if configured_models:

        models = [
            model.strip()
            for model in configured_models.split(",")
            if model.strip()
        ]

        if models:

            return models

    single_model = os.getenv("GEMINI_MODEL")

    if single_model and single_model.strip():

        models = [single_model.strip()]

        for model in DEFAULT_GEMINI_MODELS:

            if model not in models:

                models.append(model)

        return models

    return DEFAULT_GEMINI_MODELS


def create_llm(model):

    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )


def get_error_chain(error):

    errors = []
    current_error = error

    while current_error and current_error not in errors:

        errors.append(current_error)
        current_error = (
            getattr(current_error, "__cause__", None)
            or getattr(current_error, "__context__", None)
        )

    return errors


def get_error_text(error):

    return " ".join(
        str(chained_error).lower()
        for chained_error in get_error_chain(error)
    )


def get_status_code(error):

    for chained_error in get_error_chain(error):

        status_code = getattr(chained_error, "status_code", None)

        if status_code:

            return status_code

        response = getattr(chained_error, "response", None)

        if response is not None:

            status_code = getattr(response, "status_code", None)

            if status_code:

                return status_code

    return None


def is_retryable_network_error(error):

    for chained_error in get_error_chain(error):

        error_number = getattr(chained_error, "winerror", None)

        if error_number in RETRYABLE_NETWORK_ERROR_CODES:

            return True

        error_number = getattr(chained_error, "errno", None)

        if error_number in RETRYABLE_NETWORK_ERROR_CODES:

            return True

    error_text = get_error_text(error)

    return any(
        retryable_text in error_text
        for retryable_text in RETRYABLE_NETWORK_MESSAGES
    )


def wait_before_retry(attempt):

    time.sleep(min(2 ** attempt, 8))


def is_retryable_llm_error(error):

    if is_retryable_network_error(error):

        return True

    status_code = get_status_code(error)

    if status_code in RETRYABLE_STATUS_CODES:

        return True

    error_text = get_error_text(error)

    return any(
        retryable_text in error_text
        for retryable_text in [
            "429",
            "500",
            "502",
            "503",
            "504",
            "resource exhausted",
            "temporarily unavailable",
            "unavailable",
            "high demand",
            "rate limit",
        ]
    )


def should_try_next_model(error):

    status_code = get_status_code(error)

    if status_code == 404:

        return True

    error_text = get_error_text(error)

    return any(
        fallback_text in error_text
        for fallback_text in [
            "model not found",
            "not found for api version",
            "not supported for generatecontent",
        ]
    )


def invoke_llm(prompt, max_retries=3):

    last_error = None

    for model in get_gemini_models():

        model_llm = create_llm(model)
        model_failed_over = False

        for attempt in range(max_retries):

            try:

                return model_llm.invoke(prompt)

            except Exception as error:

                last_error = error

                if should_try_next_model(error):

                    print(f"Model {model} is not available. Trying next fallback...")
                    model_failed_over = True

                    break

                if not is_retryable_llm_error(error):

                    raise

                if attempt < max_retries - 1:

                    wait_before_retry(attempt)

        if not model_failed_over:

            print(f"Model {model} is temporarily unavailable. Trying next fallback...")

    raise RuntimeError(
        "Gemini is temporarily unavailable after retries and fallback models. "
        "Try again in a few minutes, or set GEMINI_MODELS in .env to other "
        "available Gemini model IDs."
    ) from last_error


def search_with_retries(query, max_results=5, max_retries=4):

    last_error = None

    for attempt in range(max_retries):

        try:

            return tavily.search(
                query=query,
                max_results=max_results
            )

        except Exception as error:

            last_error = error

            if not is_retryable_network_error(error):

                raise

            if attempt < max_retries - 1:

                print("News search connection was interrupted. Retrying...")
                wait_before_retry(attempt)

    raise RuntimeError(
        "The news search connection was interrupted after several retries. "
        "Check your internet connection, VPN, proxy, firewall, or antivirus, "
        "then run the agent again."
    ) from last_error


# Tavily Search Client
tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

# Gemini Model
llm = create_llm(get_gemini_models()[0])


def search_news():

    results = search_with_retries(
        query="Latest AI Agent News",
        max_results=5
    )

    return results["results"]


def summarize_articles(articles):

    article_text = ""

    for i, article in enumerate(articles, start=1):

        article_text += f"""
ARTICLE {i}

Title:
{article.get('title', '')}

Content:
{article.get('content', '')}

--------------------------------------------------
"""

    prompt = f"""
You are an AI Newsletter Writer.

Read all the articles below and create a newsletter.

For each article provide:

- Article Title
- 3 Bullet Point Summary

Articles:

{article_text}
"""

    response = invoke_llm(prompt)

    return response.content
