import gradio as gr
from summarizer import summarize_youtube, PERSONALITIES, DEFAULT_PERSONALITY
from rate_limiter import rate_limit, RateLimitError


def get_client_ip(request: gr.Request):
    # Share links (gradio.live) go through a proxy, so prefer the forwarded IP.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def summarize_with_limits(url, personality, request: gr.Request):
    try:
        with rate_limit(get_client_ip(request)):
            return summarize_youtube(url, personality)
    except RateLimitError as e:
        raise gr.Error(str(e))


CSS = """
.app-container { max-width: 860px; margin: 0 auto; }
#summary-card {
    border: 1px solid var(--border-color-primary);
    border-radius: 16px;
    padding: 24px 28px;
    background: var(--background-fill-secondary);
}
#summary-card h1, #summary-card h2 { margin-top: 0.6em; }
#summary-card blockquote {
    border-left: 4px solid var(--color-accent);
    padding: 8px 16px;
    margin: 12px 0;
    background: var(--background-fill-primary);
    border-radius: 8px;
}
"""

PLACEHOLDER = "_Your summary will appear here._"

with gr.Blocks(title="AI YouTube Video Summarizer") as demo:
    with gr.Column(elem_classes="app-container"):
        gr.Markdown(
            "# 🎥 AI YouTube Video Summarizer\n"
            "Paste a YouTube URL, pick a personality, and get an AI-powered summary."
        )

        url = gr.Textbox(
            label="YouTube URL",
            placeholder="Paste a YouTube video URL here...",
        )
        personality = gr.Radio(
            choices=list(PERSONALITIES.keys()),
            value=DEFAULT_PERSONALITY,
            label="Personality",
        )
        with gr.Row():
            clear_btn = gr.Button("Clear", variant="secondary", scale=1)
            submit_btn = gr.Button("✨ Summarize", variant="primary", scale=3)

        # Summary card, shown below the inputs
        summary = gr.Markdown(
            value=PLACEHOLDER,
            elem_id="summary-card",
            buttons=["copy"],
        )

    # Pressing Enter in the URL box or clicking the button both summarize
    gr.on(
        triggers=[submit_btn.click, url.submit],
        fn=summarize_with_limits,
        inputs=[url, personality],
        outputs=summary,
        # Let different users run at the same time (Gradio's default is 1 total,
        # which would queue a user's 2nd request instead of rejecting it).
        concurrency_limit=10,
    )
    clear_btn.click(
        lambda: ("", DEFAULT_PERSONALITY, PLACEHOLDER),
        outputs=[url, personality, summary],
    )
import os

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 10000)),
    share=False,
    css=CSS,
    theme=gr.themes.Soft(primary_hue="orange")
)