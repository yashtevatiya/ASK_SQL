# Hybrid Video Search SQL Agent (Google Gemini 2.0 Flash)

A production-ready SQL agent for video search, using Google Gemini 2.0 Flash, prompt tuning, and a beautiful Streamlit UI inspired by Apple’s website.

## Features
- Gemini 2.0 Flash API integration for query enhancement and SQL generation
- Prompt tuning for optimal LLM results
- Hybrid BM25 + semantic scoring
- Multi-field search (summary, description, keywords, tags, embedding text)
- Apple-style Streamlit UI with scroll animations and GIFs

## Setup
1. Clone this repo
2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
3. Set up your `videos.db` database (see `sql_agent/database.py`)
4. Run the app:
   ```sh
   streamlit run app.py
   ```
5. Enter your Gemini API key in the UI

## Customization
- Modify prompts in `app.py` or `sql_agent/agent.py` for prompt tuning
- Add more images/GIFs in the UI as desired

## License
MIT
