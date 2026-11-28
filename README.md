# Agentic Price Lookup (Local Tool-Calling Loop)

A lightweight Python agentic workflow built with the Google GenAI SDK (`google-genai`) and `gemini-3.5-flash-lite`. The script exposes a local Python function (`get_item_price`) as a structured tool so the LLM can query a local agricultural product dataset (`prices.json`) and return grounded pricing and stock status answers.

## Project Structure

```text
AgenticAIdevops/
├── agent_price_lookup.py   # Tool declaration, Gemini API orchestration, and local execution loop
├── prices.json             # 25-item local agricultural price and stock dataset
└── README.md               # Project documentation and setup instructions
