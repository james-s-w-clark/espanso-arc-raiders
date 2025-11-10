import yaml
from typing import Dict, Any


def clean_trigger(name: str) -> str:
    """
    Create Espanso trigger by removing spaces and dashes, prefixed with colon.
    E.g. 'Fireball Burner' -> ':fireballburner'
    """
    cleaned = name.replace(" ", "").replace("-", "").lower()
    return ":" + cleaned


def clean_replace_text(text: str) -> str:
    """
    Replace em-dashes (—) with simple dashes (-).
    """
    return text.replace("—", "-")


def build_espanso_dict_from_items_with_quests(items_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build Espanso dictionary structure with triggers and replacement texts correctly formatted.
    """
    matches = []
    for item_id, data in items_dict.items():
        name = data.get("name")
        quests = data.get("quests", [])
        if not name:
            continue

        trigger = clean_trigger(name)

        # Group quests by name to avoid duplicates
        quest_map = {}
        name_lower = name.lower()
        for q in quests:
            quest_name = q.get("quest_name", "Unknown Quest")
            quantity = q.get("quantity", 1)
            objectives = q.get("objectives", [])

            filtered_objs = [obj for obj in objectives if name_lower in obj.lower()]
            if not filtered_objs:
                filtered_objs = ["(no matching objective)"]

            combined_obj = " - ".join(filtered_objs)

            if quest_name not in quest_map:
                quest_map[quest_name] = {"quantity": quantity, "objectives_text": combined_obj}
            else:
                quest_map[quest_name]["quantity"] += quantity
                if combined_obj not in quest_map[quest_name]["objectives_text"]:
                    quest_map[quest_name]["objectives_text"] += " - " + combined_obj

        quest_descriptions = []
        for quest_name, info in quest_map.items():
            qty = info["quantity"]
            obj_text = info["objectives_text"]
            quest_descriptions.append(f"{qty} required - {quest_name} - {obj_text}")

        replace = f"{name}: - " + " - ".join(quest_descriptions)
        replace = clean_replace_text(replace)

        matches.append({"trigger": trigger, "replace": replace})

    return {"matches": matches}


def save_yaml(data: Dict[str, Any], filename: str = "arcraiders_quests_espanso.yml") -> None:
    """
    Serialize and save the dictionary data as YAML.
    """
    with open(filename, "w", encoding="utf-8") as f:
        yaml.dump(data, f, sort_keys=False)
