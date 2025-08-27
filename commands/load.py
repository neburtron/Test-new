
import json
import logging
from pathlib import Path

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent.parent
CHAR_DIR = BASE_DIR / "characters"

# --- Logging ---
logging.basicConfig(
    filename=BASE_DIR / "character_load.log",
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def load_character(filename: str):
    """
    Load a character JSON file from the characters directory.
    
    Args:
        filename (str): The name of the JSON file (with or without .json).
    
    Returns:
        dict: Character data if successful, otherwise None.
    """
    if not filename.endswith(".json"):
        filename += ".json"

    filepath = CHAR_DIR / filename

    try:
        with filepath.open("r", encoding="utf-8") as f:
            data = json.load(f)

        # Validate schema
        required_keys = {
            "name", "age", "traits", "bio",
            "reputation", "values", "goal",
            "world", "notes"
        }
        missing = required_keys - data.keys()
        if missing:
            raise ValueError(f"Missing keys: {missing}")

        return data

    except Exception as e:
        logging.error(f"Failed to load {filename}: {e}")
        return None



TRAIT_DESCRIPTORS = {
    "Impulsiveness": [
        ("Calculated", -10.0),
        ("Restrained", -8.5),
        ("Cautious", -6.0),
        ("Careful", -3.0),
        ("Measured", 0.0),
        ("Spontaneous", 3.0),
        ("Rash", 6.0),
        ("Reckless", 8.5),
        ("Wild", 10.0),
    ],
    "Ambition": [
        ("Apathetic", -10.0),
        ("Unmotivated", -8.5),
        ("Modest", -6.0),
        ("Content", -3.0),
        ("Steady", 0.0),
        ("Driven", 3.0),
        ("Aspiring", 6.0),
        ("Zealous", 8.5),
        ("Obsessive", 10.0),
    ],
    "Loyalty": [
        ("Treacherous", -10.0),
        ("Fickle", -8.5),
        ("Unreliable", -6.0),
        ("Detached", -3.0),
        ("Fair", 0.0),
        ("Reliable", 3.0),
        ("Devoted", 6.0),
        ("Steadfast", 8.5),
        ("Fanatical", 10.0),
    ],
    "Extraversion": [
        ("Hermitic", -10.0),
        ("Withdrawn", -8.5),
        ("Reserved", -6.0),
        ("Quiet", -3.0),
        ("Balanced", 0.0),
        ("Sociable", 3.0),
        ("Outgoing", 6.0),
        ("Gregarious", 8.5),
        ("Flamboyant", 10.0),
    ],
    "Discipline": [
        ("Chaotic", -10.0),
        ("Unruly", -8.5),
        ("Undisciplined", -6.0),
        ("Relaxed", -3.0),
        ("Flexible", 0.0),
        ("Orderly", 3.0),
        ("Structured", 6.0),
        ("Rigid", 8.5),
        ("Inflexible", 10.0),
    ],
    "Wisdom": [
        ("Foolish", -10.0),
        ("Naïve", -8.5),
        ("Shortsighted", -6.0),
        ("Unwise", -3.0),
        ("Practical", 0.0),
        ("Perceptive", 3.0),
        ("Insightful", 6.0),
        ("Sagacious", 8.5),
        ("Oracular", 10.0),
    ],
    "Intelligence": [
        ("Vacant", -10.0),
        ("Dull", -8.5),
        ("Simple", -6.0),
        ("Unlearned", -3.0),
        ("Average", 0.0),
        ("Clever", 3.0),
        ("Smart", 6.0),
        ("Brilliant", 8.5),
        ("Genius", 10.0),
    ],
    "Charisma": [
        ("Repellent", -10.0),
        ("Awkward", -8.5),
        ("Unremarkable", -6.0),
        ("Bland", -3.0),
        ("Pleasant", 0.0),
        ("Likable", 3.0),
        ("Charming", 6.0),
        ("Magnetic", 8.5),
        ("Enchanting", 10.0),
    ],
    "Optimism": [
        ("Despairing", -10.0),
        ("Hopeless", -8.5),
        ("Cynical", -6.0),
        ("Doubtful", -3.0),
        ("Realistic", 0.0),
        ("Hopeful", 3.0),
        ("Confident", 6.0),
        ("Positive", 8.5),
        ("Radiant", 10.0),
    ],
    "Insanity": [
        ("Unflappable", -10.0),
        ("Stoic", -8.5),
        ("Calm", -6.0),
        ("Stable", -3.0),
        ("Balanced", 0.0),
        ("Quirky", 3.0),
        ("Erratic", 6.0),
        ("Volatile", 8.5),
        ("Manic", 10.0),
    ],
}

def describe_trait(trait: str, value: float) -> str:
    """Return the closest descriptor for a given trait and numeric value."""
    if trait not in TRAIT_DESCRIPTORS:
        raise ValueError(f"Unknown trait: {trait}")
    
    descriptors = TRAIT_DESCRIPTORS[trait]
    # Find the descriptor whose anchor value is closest to the given value
    closest = min(descriptors, key=lambda d: abs(d[1] - value))
    descriptor, anchor_value = closest
    return f"{trait}: {descriptor} ({value:.1f})"




if __name__ == "__main__":
    # Example interactive usage (for testing)
    name = input("Enter character filename (without .json): ").strip()
    char = load_character(name)
    if char:
        print(f"\nLoaded {char['name']} (age {char['age']})")
        print(f"Goal: {char['goal']}\n")

        print("Traits:")
        for trait, trait_data in char["traits"].items():
            tname = trait

            raw_value = trait_data.get("value", 0.0)
            descriptor = trait_data.get("descriptor")
                
            try:
                # Prefer stored descriptor if available
                if descriptor:
                    print(f"  {tname}: {descriptor}")
                else:
                    print("  " + describe_trait(tname, float(raw_value)))
            except ValueError:
                print(f"  {tname}: {raw_value}")


    else:
        print("Error: Could not load character, check logs.")
