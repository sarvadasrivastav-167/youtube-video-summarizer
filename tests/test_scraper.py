
import unittest
from unittest.mock import patch, MagicMock
import os

from scraper import get_video_id, transcribe_youtube


class TestYouTubeTranscriber(unittest.TestCase):

    def test_get_video_id(self):
        url = "https://www.youtube.com/watch?v=abcdefghijk"
        self.assertEqual(get_video_id(url), "abcdefghijk")

    def test_get_video_id_short_url(self):
        url = "https://youtu.be/abcdefghijk"
        self.assertEqual(get_video_id(url), "abcdefghijk")

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            get_video_id("https://google.com")

    @patch("scraper.YouTubeTranscriptApi")
    def test_transcribe_youtube(self, mock_api):
        mock_transcript = [
            MagicMock(text="Hello everyone"),
            MagicMock(text="Welcome to Python")
        ]

        # scraper calls api.list(video_id), picks the first transcript,
        # then calls .fetch() on it
        mock_selected = MagicMock(language="English")
        mock_selected.fetch.return_value = mock_transcript
        mock_api.return_value.list.return_value = [mock_selected]

        filename = transcribe_youtube(
            "https://www.youtube.com/watch?v=abcdefghijk"
        )

        self.assertEqual(filename, "abcdefghijk_transcript.txt")
        # Delete the file even if an assertion below fails
        self.addCleanup(os.remove, filename)

        mock_api.return_value.list.assert_called_once_with("abcdefghijk")
        self.assertTrue(os.path.exists(filename))

        with open(filename, encoding="utf-8") as file:
            content = file.read()

        self.assertEqual(
            content,
            "Hello everyone\nWelcome to Python"
        )


if __name__ == "__main__":
    unittest.main()
