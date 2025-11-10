from data import fetch_and_cache_all_pages, extract_required_items_with_quests
from espanso_generator import build_espanso_dict_from_items_with_quests, save_yaml


def main():
    quests_data = fetch_and_cache_all_pages("quests", "arcraiders_quests.json")
    print(f"Fetched total {len(quests_data.get('data', []))} quests.")

    required_items = extract_required_items_with_quests(quests_data)
    print(f"Extracted {len(required_items)} unique quest-required items.")

    espanso_dict = build_espanso_dict_from_items_with_quests(required_items)
    save_yaml(espanso_dict)
    print(f"Espanso dictionary saved to 'arcraiders_quests_espanso.yml'")


if __name__ == "__main__":
    main()
