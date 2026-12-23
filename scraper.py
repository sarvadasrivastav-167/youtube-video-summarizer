
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse
import re

def get_video_id(url):
    patterns = [
        r"(?:v=)([a-zA-Z0-9_-]{11})",
        r"youtu\.be/([a-zA-Z0-9_-]{11})",
        r"youtube\.com/embed/([a-zA-Z0-9_-]{11})",
        r"youtube\.com/shorts/([a-zA-Z0-9_-]{11})"
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    raise ValueError("Invalid YouTube URL")


def transcribe_youtube(url):
    try:
        video_id = get_video_id(url)

        api = YouTubeTranscriptApi()
        # Get all available transcripts
        transcript_list = api.list(video_id)

        # Select the first available transcript
        selected_transcript = next(iter(transcript_list))

        print(f"Selected language: {selected_transcript.language}")

        transcript = selected_transcript.fetch()


        text = "\n".join(
            snippet.text for snippet in transcript
        )

        filename = f"{video_id}_transcript.txt"

        with open(filename, "w", encoding="utf-8") as file:
            file.write(text)

        print(f"\nTranscript saved successfully: {filename}")

        return filename

    except Exception as e:
        print(f"Error: {e}")



