import os
import json
import requests
import yaml

API_CACHE_FILES = {
    "quests": "arcraiders_quests.json",
}

API_BASE_URL = "https://metaforge.app/api/arc-raiders"


def fetch_and_cache(api_path):
    filename = API_CACHE_FILES.get(api_path)
    if not filename:
        raise ValueError(f"No cache filename configured for API path: {api_path}")

    if os.path.isfile(filename):
        print(f"Loading cached data from {filename}")
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)

    url = f"{API_BASE_URL}/{api_path}"
    print(f"Downloading data from {url}")
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return data


def extract_required_items(quests_data):
    """
    Returns a dict mapping item IDs to item info with aggregated quantities needed for all quests.
    """
    required_items = {}
    for quest in quests_data.get("data", []):
        for req in quest.get("required_items", []):
            item = req.get("item", {})
            item_id = item.get("id")
            quantity = int(req.get("quantity", 1))

            if not item_id:
                continue

            if item_id not in required_items:
                required_items[item_id] = {
                    "name": item.get("name"),
                    "quantity": quantity,
                }
            else:
                required_items[item_id]["quantity"] += quantity

    return required_items


def build_espanso_dict_from_items(items_dict):
    """
    Builds an Espanso dictionary from items dict keyed by item_id,
    using item 'name' as replacement text and colon + lowercase item name (spaces replaced by underscores) as trigger.
    """
    matches = []
    for item_id, data in items_dict.items():
        name = data.get("name")
        if not name:
            continue

        trigger = ":" + name.lower().replace(" ", "_").replace("-", "_")
        replace = f"{name} (Quest Required Qty: {data['quantity']})"
        matches.append({"trigger": trigger, "replace": replace})

    return {"matches": matches}


def save_yaml(data, filename="arcraiders_quests_espanso.yml"):
    with open(filename, "w", encoding="utf-8") as f:
        yaml.dump(data, f, sort_keys=False)


def main():
    quests_data = fetch_and_cache("quests")
    required_items = extract_required_items(quests_data)
    print(f"Extracted {len(required_items)} unique quest-required items.")

    espanso_dict = build_espanso_dict_from_items(required_items)
    save_yaml(espanso_dict)
    print(f"Espanso dictionary saved to 'arcraiders_quests_espanso.yml'")


if __name__ == "__main__":
    main()
