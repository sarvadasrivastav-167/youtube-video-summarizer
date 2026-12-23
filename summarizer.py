from openai import OpenAI
from dotenv import load_dotenv
from scraper import transcribe_youtube

load_dotenv()
client = OpenAI()

# Rules every personality follows
BASE_RULES = """
Summarize the YouTube transcript.
Always write the summary in English,
regardless of the transcript's original language.

Format the summary in Markdown with these sections, in this order:

1. A level-2 heading (##) with a short, catchy title you write yourself
   based on the video's content (no more than 10 words).
2. A blockquote line starting with "> **TL;DR:**" followed by one or two
   sentences on what the video is about.
3. A "### 🔑 Key Points" heading with 4 to 6 bullets, most important first.
   Each bullet starts with a bold short label, then one sentence.
4. A "### 💡 Takeaways" heading with 2 or 3 bullets on what the viewer
   should remember or do.
5. A "### 🏷️ Keywords" heading with 4 to 6 relevant keywords, each in
   backticks, separated by " · ".

Here is an example of the format for a video about making coffee
(write your own content for the actual video, never copy this example):

## Brew Café-Quality Coffee at Home

> **TL;DR:** A barista shows how fresh beans, the right grind and the
> correct water temperature make home coffee taste like a café's.

### 🔑 Key Points
- **Fresh beans:** Use beans roasted within the last two to three weeks.
- **Grind size:** Match the grind to your brewing method.
- **Water temperature:** Aim for 90-96°C to avoid bitter coffee.
- **Ratio:** Use about 1 gram of coffee for every 16 grams of water.

### 💡 Takeaways
- Buy a burr grinder before buying a fancy machine.
- Weigh your coffee instead of using scoops.

### 🏷️ Keywords
`coffee` · `brewing` · `barista tips` · `home cafe`

Keep the whole summary under 250 words.
"""

# One system prompt per personality (the keys are shown as buttons in the app)
PERSONALITIES = {
    "🙂 Friendly": """
You are a warm, upbeat YouTube video summarizer.
Write like a helpful friend: encouraging, clear and positive.
""",
    "😏 Snarky": """
You are a witty, sarcastic YouTube video summarizer.
Add playful snark and dry humor, but keep every fact accurate.
""",
    "🧒 Explain like I'm 5": """
You are explaining a YouTube video to a 5-year-old.
Use very simple words, short sentences and fun comparisons.
Avoid jargon completely.
""",
    "💼 Professional": """
You are a professional analyst summarizing a YouTube video.
Use a formal, concise tone. Lead with the key takeaways.
""",
}

DEFAULT_PERSONALITY = "🙂 Friendly"


def summarize_youtube(url, personality=DEFAULT_PERSONALITY):
    # Fetch and save transcript
    transcript_file = transcribe_youtube(url)
    if not transcript_file:
        raise ValueError("Could not get a transcript for this video.")

    # Read transcript
    with open(transcript_file, "r", encoding="utf-8") as file:
        transcript = file.read()

    # Build the system prompt from the chosen personality
    system_prompt = PERSONALITIES.get(personality, PERSONALITIES[DEFAULT_PERSONALITY]) + BASE_RULES

    # Generate summary
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": transcript},
        ],
    )

    return response.choices[0].message.content
