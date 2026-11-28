# First Tool-Using AI (Local Price Lookup)

## Overview
A minimal Python tool-use loop where an LLM calls a local `get_item_price` function against `prices.json` instead of guessing prices.

## Tool-Use Loop Steps
1. **Prompt + Tool Schema:** The script sends the user's question and the `get_item_price` JSON schema to the model.
2. **Tool Call Decision:** The model decides to invoke `get_item_price` and returns the item argument.
3. **Local Execution:** Python runs `get_item_price(item_name)` and reads local `prices.json`.
4. **Tool Output Returned:** The script sends the JSON result back as a tool message to the model.
5. **Final Answer:** The model uses the returned data to generate the final response for the user.

## Setup & Run
1. Install dependencies: `pip install openai`
2. Set your API key: `export OPENAI_API_KEY="your_key_here"`
3. Run the script: `python agent_price_lookup.py`
