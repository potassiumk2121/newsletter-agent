# AI Newsletter Agent

A Streamlit app that researches recent AI agent news, summarizes the articles with Gemini, reviews the draft newsletter, and saves the final result as `newsletter.html`.

## Features

- Searches for recent AI agent news using Tavily.
- Generates a newsletter summary with Google Gemini.
- Reviews and improves the newsletter before saving.
- Retries temporary Gemini overloads and interrupted network connections.
- Supports Gemini fallback models through environment variables.

## Project Structure

```text
.
├── app.py              # Streamlit UI
├── agent.py            # Newsletter workflow
├── tools.py            # Tavily search, Gemini calls, retries, fallbacks
├── requirements.txt    # Python dependencies
└── .env                # Local API keys and optional model settings
```

## Setup

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
TAVILY_API_KEY=your_tavily_api_key
GOOGLE_API_KEY=your_google_api_key
```

Optional Gemini model settings:

```env
GEMINI_MODEL=gemini-2.5-flash
```

Or provide a fallback order:

```env
GEMINI_MODELS=gemini-3.5-flash,gemini-2.5-flash-lite,gemini-2.5-flash
```

## Run

Start the Streamlit app:

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, enter the newsletter goal, and click **Run Agent**.

## Output

When the workflow completes, the reviewed newsletter is:

- Displayed in the Streamlit app.
- Saved locally as `newsletter.html`.

## Troubleshooting

If Gemini returns `503 UNAVAILABLE`, the app retries and then tries fallback models.

If Windows reports `[WinError 10053]`, the app retries interrupted network calls. If it still fails, check your internet connection, VPN, proxy, firewall, or antivirus settings.
