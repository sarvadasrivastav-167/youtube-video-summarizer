# 🎥 AI YouTube Video Summarizer

Paste a YouTube link, pick a personality, and get a short AI-written summary of the video.

Built with [Gradio](https://www.gradio.app/), [youtube-transcript-api](https://pypi.org/project/youtube-transcript-api/) and the OpenAI API (`gpt-4o-mini`).

## Features

- **Four personalities:** 🙂 Friendly, 😏 Snarky, 🧒 Explain like I'm 5, 💼 Professional
- **Consistent format:** title, TL;DR, key points, takeaways and keywords
- **Any language:** works with videos in other languages; summaries are always in English
- **Rate limiting:** 5 summaries per hour and 1 at a time per user (by IP)

## Setup

Requires Python 3.10+ and an OpenAI API key.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
OPENAI_API_KEY=your-key-here
```

## Run

```bash
python app.py
```

Open the local link it prints (`http://127.0.0.1:7860`). A public `gradio.live` link is also printed, because the app launches with `share=True`.

## Tests

```bash
python -m unittest discover -s tests
```

## Project structure

| File | What it does |
|---|---|
| `app.py` | Gradio web interface |
| `scraper.py` | Gets the video's transcript and saves it as `<video_id>_transcript.txt` |
| `summarizer.py` | Sends the transcript to OpenAI with the chosen personality prompt |
| `rate_limiter.py` | Per-IP request limits |
| `tests/` | Unit tests for the scraper |

## Notes

- Rate limits are stored in memory and reset when the app restarts. To change them, edit `MAX_REQUESTS_PER_WINDOW` and `WINDOW_SECONDS` in `rate_limiter.py`.
- Videos without captions or transcripts can't be summarized.
