import os
import json
import requests
import yaml

API_CACHE_FILES = {
    "quests": "arcraiders_quests.json",
}

API_BASE_URL = "https://metaforge.app/api/arc-raiders"


def fetch_and_cache_all_pages(api_path):
    filename = API_CACHE_FILES.get(api_path)
    if not filename:
        raise ValueError(f"No cache filename configured for API path: {api_path}")

    if os.path.isfile(filename):
        print(f"Loading cached data from {filename}")
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)

    all_data = []
    page = 1
    limit = 40

    while True:
        url = f"{API_BASE_URL}/{api_path}?page={page}&limit={limit}"
        print(f"Fetching page {page}: {url}")
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        page_data = data.get("data", [])
        pagination = data.get("pagination", {})
        print(f"Page {page} data count: {len(page_data)}")
        print(f"Pagination info: {pagination}")

        all_data.extend(page_data)

        if not pagination.get("hasNextPage", False):
            print("No next page, finished fetching.")
            break
        page += 1

    result = {"data": all_data}
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result


def extract_required_items_with_quests(quests_data):
    """
    Returns a dict mapping item IDs to dicts containing:
    - 'name': item name
    - 'quests': list of quest names and objectives requiring the item
    """
    required_items = {}

    for quest in quests_data.get("data", []):
        quest_name = quest.get("name", "Unknown Quest")
        objectives = quest.get("objectives", [])
        for req in quest.get("required_items", []):
            item = req.get("item", {})
            item_id = item.get("id")
            item_name = item.get("name")
            if not item_id:
                continue

            if item_id not in required_items:
                required_items[item_id] = {
                    "name": item_name,
                    "quests": []
                }

            # Append the quest info
            required_items[item_id]["quests"].append({
                "quest_name": quest_name,
                "objectives": objectives
            })

    return required_items


def build_espanso_dict_from_items_with_quests(items_dict):
    """
    Builds an Espanso dictionary where the replace field includes
    the item name, and all quests and objectives that require it.
    """
    matches = []
    for item_id, data in items_dict.items():
        name = data.get("name")
        quests = data.get("quests", [])
        if not name:
            continue

        trigger = ":" + name.lower().replace(" ", "_").replace("-", "_")

        # Create a multiline replacement text with quest names and their objectives
        quest_descriptions = []
        for q in quests:
            quest_name = q.get("quest_name", "Unknown Quest")
            objectives = q.get("objectives", [])
            # Escape newlines for Espanso literal display
            objectives_text = "\\n  - ".join(objectives) if objectives else "No objectives listed"
            quest_descriptions.append(f"{quest_name}:\\n  - {objectives_text}")

        replace = f"{name} (Required in quests):\\n" + "\\n\\n".join(quest_descriptions)

        matches.append({"trigger": trigger, "replace": replace})

    return {"matches": matches}


def save_yaml(data, filename="arcraiders_quests_espanso.yml"):
    with open(filename, "w", encoding="utf-8") as f:
        yaml.dump(data, f, sort_keys=False)


def main():
    quests_data = fetch_and_cache_all_pages("quests")
    print(f"Fetched total {len(quests_data.get('data', []))} quests.")

    required_items = extract_required_items_with_quests(quests_data)
    print(f"Extracted {len(required_items)} unique quest-required items.")

    espanso_dict = build_espanso_dict_from_items_with_quests(required_items)
    save_yaml(espanso_dict)
    print(f"Espanso dictionary saved to 'arcraiders_quests_espanso.yml'")


if __name__ == "__main__":
    main()
