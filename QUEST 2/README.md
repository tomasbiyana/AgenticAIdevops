# Daily Trends Digest Agent (Nexlevr Quest 2)

An autonomous Python AI agent built with **`smolagents`** and the **Google GenAI SDK (`gemini-3.5-flash-lite`)** that monitors 5 real-time industry RSS feeds and generates a daily 5-bullet brand content digest with direct source links and actionable social media post ideas.

## What It Does
1. **Fetches Live Industry News:** Uses a custom `@tool` (`fetch_industry_news`) powered by `feedparser` to pull the latest headlines, snippets, and URLs from 5 major tech RSS feeds:
   - TechCrunch
   - The Verge
   - Ars Technica
   - Wired
   - Hacker News
2. **Synthesizes & Ideates:** A `CodeAgent` evaluates the retrieved articles, selects the 5 highest-signal trends, and formats a daily digest containing:
   - Trend summary
   - Source attribution & direct article URL
   - Concrete social media post idea tailored for a tech/AI brand

## Project Setup

### 1. Prerequisites
- Python 3.10+
- A Google Gemini API key

### 2. Install Dependencies
```bash
pip install smolagents google-genai feedparser python-dotenv
