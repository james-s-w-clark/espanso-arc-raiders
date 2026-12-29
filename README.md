# espanso-arc-raiders

A small Python generator that builds an [Espanso](https://espanso.org/) text-expansion config for **ARC Raiders**, so you can quickly look up whether a looted item is needed for quests without alt-tabbing to a wiki.

## How It Works

1. `data.py` fetches and caches ARC Raiders quest data into `arcraiders_quests.json` and extracts all quest-required items.
2. `espanso_generator.py` builds lowercase colon-prefixed triggers (e.g. `Fireball Burner` -> `:fireballburner`) mapped to the matching quest names, required quantities, and objectives.
3. Outputs `arcraiders_quests_espanso.yml`, ready to drop into your Espanso `match/` directory.

## Usage

```bash
pip install requests pyyaml
python run_generator.py
```

Copy the generated `arcraiders_quests_espanso.yml` into your Espanso config's `match/` folder (or run `espanso_package_setup.py`), then type `:itemname` anywhere to expand its quest requirements.

## Files

- `run_generator.py` — Entry point: fetches quest data and generates the Espanso YAML.
- `data.py` — Quest API fetcher, local JSON cache, and item-to-quest extractor.
- `espanso_generator.py` — Trigger normalizer and YAML serializer.
- `espanso_package_setup.py` — Helper for packaging the generated YAML into an Espanso package layout.
