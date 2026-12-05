import os
import feedparser
from google import genai
from google.genai import types
from smolagents import ChatMessage, CodeAgent, Model, tool

# ---------------------------------------------------------
# 1. NATIVE GEMINI MODEL WRAPPER (AVOIDS OPENAI 404 ISSUES)
# ---------------------------------------------------------
class NativeGeminiModel(Model):
    def __init__(self, model_id: str = "gemini-3.5-flash-lite", api_key: str | None = None):
        super().__init__(model_id=model_id)
        self.client = genai.Client(api_key=api_key)

    def generate(self, messages, stop_sequences=None, **kwargs) -> ChatMessage:
        prompt_parts = []
        for msg in messages:
            role = getattr(msg, "role", None) or msg.get("role", "user")
            content = getattr(msg, "content", None) or msg.get("content", "")
            if isinstance(content, list):
                text_items = [c.get("text", "") for c in content if isinstance(c, dict)]
                content = "\n".join(text_items)
            prompt_parts.append(f"{role.upper()}: {content}")

        response = self.client.models.generate_content(
            model=self.model_id,
            contents="\n\n".join(prompt_parts),
            config=types.GenerateContentConfig(
                temperature=0.3,
                stop_sequences=stop_sequences,
            ),
        )
        return ChatMessage(role="assistant", content=response.text or "")


# ---------------------------------------------------------
# 2. RSS READER TOOL (5 REAL TECH NEWS FEEDS)
# ---------------------------------------------------------
TECH_RSS_FEEDS = [
    ("TechCrunch", "https://techcrunch.com/feed/"),
    ("The Verge", "https://www.theverge.com/rss/index.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
    ("Wired", "https://www.wired.com/feed/rss"),
    ("Hacker News", "https://hnrss.org/frontpage"),
]


@tool
def fetch_industry_news(max_per_feed: int = 3) -> str:
    """Fetches the latest headlines, summaries, and source URLs from 5 major tech RSS feeds.

    Args:
        max_per_feed: Number of top articles to pull from each of the 5 RSS feeds.
    """
    collected = []
    for source_name, url in TECH_RSS_FEEDS:
        feed = feedparser.parse(url)
        entries = feed.entries[:max_per_feed]
        if not entries:
            collected.append(f"### {source_name}\n- No articles retrieved.")
            continue

        lines = [f"### {source_name}"]
        for entry in entries:
            title = entry.get("title", "Untitled").strip()
            link = entry.get("link", "").strip()
            summary = entry.get("summary", "")[:220].replace("\n", " ").strip()
            lines.append(f"- **{title}** | Link: {link} | Snippet: {summary}")
        collected.append("\n".join(lines))

    return "\n\n".join(collected)


# ---------------------------------------------------------
# 3. RUN THE DAILY TRENDS DIGEST AGENT
# ---------------------------------------------------------
if __name__ == "__main__":
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Set GEMINI_API_KEY first: set GEMINI_API_KEY=your_key_here")

    # Note: If gemini-2.5-flash gives 404 on your key, switch to "gemini-3.5-flash-lite" or "gemini-2.0-flash"
    model = NativeGeminiModel(model_id="gemini-3.5-flash-lite", api_key=api_key)

    agent = CodeAgent(
        tools=[fetch_industry_news],
        model=model,
        instructions=(
            "You are a social media strategist for a tech & AI brand. "
            "Use the fetch_industry_news tool to read today's 5 RSS feeds, pick the top 5 most "
            "interesting trends across the sources, and produce a clean 5-bullet daily digest. "
            "Every bullet MUST include: (1) Trend Summary, (2) Source Name & Direct Link, and "
            "(3) A concrete social media post idea for our brand."
        ),
        verbosity_level=1,
        max_steps=4,
    )

    digest = agent.run(
        "Fetch today's tech news from our 5 RSS feeds and create our 5-bullet daily trends digest with source links and brand post ideas."
    )
    print("\n=== DAILY BRAND TRENDS DIGEST ===\n")
    print(digest)
