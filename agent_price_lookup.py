import json
import time
from google import genai
from google.genai import types


def get_item_price(item_name: str) -> dict:
    """Look up price, unit, category, and stock status for an item from local prices.json."""
    with open("prices.json", "r", encoding="utf-8") as f:
        catalog = json.load(f)

    query = item_name.strip().lower()

    if query in catalog:
        return {"item": query, **catalog[query]}

    for key, details in catalog.items():
        if query in key:
            return {"item": key, **details}

    return {"item": item_name, "error": "Item not found in local prices.json"}


price_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_item_price",
            description="Look up price, unit, category, and stock status for an item from local prices.json.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "item_name": types.Schema(
                        type=types.Type.STRING,
                        description="The product or item name to look up.",
                    )
                },
                required=["item_name"],
            ),
        )
    ]
)


def ask_with_price_tool(user_prompt: str, model_name: str = "gemini-3.5-flash-lite") -> str:
    client = genai.Client(http_options=types.HttpOptions(timeout=20000))
    config = types.GenerateContentConfig(tools=[price_tool])

    t0 = time.perf_counter()
    contents = [user_prompt]
    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=config,
    )
    print(f"[Step 1-2 Model Decision] {time.perf_counter() - t0:.2f}s")

    if response.function_calls:
        contents.append(response.candidates[0].content)

        for call in response.function_calls:
            args = call.args or {}
            item_arg = args.get("item_name", "")
            print(f"[Step 3 Local Execution] Calling get_item_price(item_name={item_arg!r})")

            result = get_item_price(item_arg)
            print(f"[Step 4 Tool Result] {json.dumps(result)}")

            tool_part = types.Part.from_function_response(
                name=call.name,
                response={"result": result},
            )
            contents.append(types.Content(role="user", parts=[tool_part]))

        t1 = time.perf_counter()
        final_response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )
        print(f"[Step 5 Final Answer] {time.perf_counter() - t1:.2f}s")
        return final_response.text or ""

    return response.text or ""


if __name__ == "__main__":
    test_queries = [
        "What is the price and stock status of green mung beans?",
        "How much is a 50kg bag of DAP fertilizer?",
        "Do you have dragon fruit in stock?",
    ]
    for q in test_queries:
        print(f"\n--- Question: {q} ---")
        answer = ask_with_price_tool(q)
        print(f"Final Answer: {answer}")
