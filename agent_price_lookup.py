import json

def get_item_price(item_name: str) -> dict:
    with open("prices.json", "r", encoding="utf-8") as f:
        catalog = json.load(f)

    query = item_name.strip().lower()

    if query in catalog:
        return {"item": query, **catalog[query]}

    for key, details in catalog.items():
        if query in key:
            return {"item": key, **details}

    return {"item": item_name, "error": "Item not found in local prices.json"}
