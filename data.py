import os
import json
import requests
from typing import Dict, Any

API_CACHE_FILES = {
    "quests": "arcraiders_quests.json",
}

API_BASE_URL = "https://metaforge.app/api/arc-raiders"


def fetch_and_cache_all_pages(api_path: str, cache_file: str) -> Dict[str, Any]:
    """
    Fetch all paginated data from API and cache it locally.
    Return the combined data as a dict.
    """
    if os.path.isfile(cache_file):
        print(f"Loading cached data from {cache_file}")
        with open(cache_file, "r", encoding="utf-8") as f:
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
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result


def extract_required_items_with_quests(quests_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse quests data to map items to quests requiring them with quantity and objectives.
    """
    required_items = {}

    for quest in quests_data.get("data", []):
        quest_name = quest.get("name", "Unknown Quest")
        objectives = quest.get("objectives", [])
        for req in quest.get("required_items", []):
            item = req.get("item", {})
            item_id = item.get("id")
            item_name = item.get("name")
            quantity = int(req.get("quantity", 1))
            if not item_id:
                continue

            if item_id not in required_items:
                required_items[item_id] = {
                    "name": item_name,
                    "quests": []
                }

            required_items[item_id]["quests"].append({
                "quest_name": quest_name,
                "objectives": objectives,
                "quantity": quantity
            })

    return required_items
