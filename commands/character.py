import json
import random
import logging
from pathlib import Path

import generation as gen  # works because main.py sets PYTHONPATH

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent.parent
NAMES_DIR = BASE_DIR / "names"
CHAR_DIR = BASE_DIR / "characters"
FIRST_FILE = NAMES_DIR / "first.txt"
LAST_FILE = NAMES_DIR / "last.txt"

TRAITS = [
    "Impulsiveness",
    "Ambition",
    "Loyalty",
    "Extraversion",
    "Discipline",
    "Wisdom",
    "Intelligence",
    "Charisma",
    "Optimism",
    "Insanity",
]

# --- Logging ---
logging.basicConfig(
    filename=BASE_DIR / "character_gen.log",
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# --- Trait descriptors ---
TRAIT_DESCRIPTORS = {
    "Impulsiveness": [
        ("Calculated", -10.0), ("Restrained", -8.5), ("Cautious", -6.0),
        ("Careful", -3.0), ("Measured", 0.0), ("Spontaneous", 3.0),
        ("Rash", 6.0), ("Reckless", 8.5), ("Wild", 10.0),
    ],
    "Ambition": [
        ("Apathetic", -10.0), ("Unmotivated", -8.5), ("Modest", -6.0),
        ("Content", -3.0), ("Steady", 0.0), ("Driven", 3.0),
        ("Aspiring", 6.0), ("Zealous", 8.5), ("Obsessive", 10.0),
    ],
    "Loyalty": [
        ("Treacherous", -10.0), ("Fickle", -8.5), ("Unreliable", -6.0),
        ("Detached", -3.0), ("Fair", 0.0), ("Reliable", 3.0),
        ("Devoted", 6.0), ("Steadfast", 8.5), ("Fanatical", 10.0),
    ],
    "Extraversion": [
        ("Hermitic", -10.0), ("Withdrawn", -8.5), ("Reserved", -6.0),
        ("Quiet", -3.0), ("Balanced", 0.0), ("Sociable", 3.0),
        ("Outgoing", 6.0), ("Gregarious", 8.5), ("Flamboyant", 10.0),
    ],
    "Discipline": [
        ("Chaotic", -10.0), ("Unruly", -8.5), ("Undisciplined", -6.0),
        ("Relaxed", -3.0), ("Flexible", 0.0), ("Orderly", 3.0),
        ("Structured", 6.0), ("Rigid", 8.5), ("Inflexible", 10.0),
    ],
    "Wisdom": [
        ("Foolish", -10.0), ("Naïve", -8.5), ("Shortsighted", -6.0),
        ("Unwise", -3.0), ("Practical", 0.0), ("Perceptive", 3.0),
        ("Insightful", 6.0), ("Sagacious", 8.5), ("Oracular", 10.0),
    ],
    "Intelligence": [
        ("Vacant", -10.0), ("Dull", -8.5), ("Simple", -6.0),
        ("Unlearned", -3.0), ("Average", 0.0), ("Clever", 3.0),
        ("Smart", 6.0), ("Brilliant", 8.5), ("Genius", 10.0),
    ],
    "Charisma": [
        ("Repellent", -10.0), ("Awkward", -8.5), ("Unremarkable", -6.0),
        ("Bland", -3.0), ("Pleasant", 0.0), ("Likable", 3.0),
        ("Charming", 6.0), ("Magnetic", 8.5), ("Enchanting", 10.0),
    ],
    "Optimism": [
        ("Despairing", -10.0), ("Hopeless", -8.5), ("Cynical", -6.0),
        ("Doubtful", -3.0), ("Realistic", 0.0), ("Hopeful", 3.0),
        ("Confident", 6.0), ("Positive", 8.5), ("Radiant", 10.0),
    ],
    "Insanity": [
        ("Unflappable", -10.0), ("Stoic", -8.5), ("Calm", -6.0),
        ("Stable", -3.0), ("Balanced", 0.0), ("Quirky", 3.0),
        ("Erratic", 6.0), ("Volatile", 8.5), ("Manic", 10.0),
    ],
}

def random_trait_value():
    return round(random.uniform(-10, 10), 1)

def describe_trait(trait: str, value: float) -> str:
    """Return descriptor for trait value (closest anchor)."""
    descriptors = TRAIT_DESCRIPTORS.get(trait, [])
    if not descriptors:
        return f"{trait}: {value:.1f}"
    closest = min(descriptors, key=lambda d: abs(d[1] - value))
    return f"{closest[0]} ({value:.1f})"

def generate_character(max_retries=50):
    # Load names
    first_names = load_names(FIRST_FILE)
    last_names = load_names(LAST_FILE)

    if not first_names or not last_names:
        raise RuntimeError("Name files missing or empty, see logs.")

    CHAR_DIR.mkdir(parents=True, exist_ok=True)

    for attempt in range(max_retries):
        firstname = random.choice(first_names)
        lastname = random.choice(last_names)
        fullname = f"{firstname} {lastname}"
        filename = f"{firstname}_{lastname}.json"
        filepath = CHAR_DIR / filename

        if filepath.exists():
            continue  # Already taken, retry

        # Traits with descriptors baked in
        traits = {}
        for trait in TRAITS:
            value = random_trait_value()
            traits[trait] = {
                "value": value,
                "descriptor": describe_trait(trait, value)
            }

        age = random.randint(15, 100)

        # Bios + plans
        print(f"Generating bio for {fullname}...")
        bios = generate_bios(fullname, traits, age)

        character_data = {
            "name": fullname,
            "age": age,
            "traits": traits,
            "bio": bios.bio,
            "reputation": bios.reputation,
            "values": getattr(bios, "values", "Unknown"),
            "goal": bios.goal,
            "world": getattr(bios, "world", "Unknown"),
            "notes": getattr(bios, "notes", ""),
            "plans": {
                "short_term": getattr(bios, "short_term", "None."),
                "mid_term": getattr(bios, "mid_term", "None."),
                "long_term": getattr(bios, "long_term", "None."),
            },
        }

        filepath.write_text(
            json.dumps(character_data, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )
        return fullname, filepath

    raise RuntimeError("Failed to generate unique name after max retries")

def generate_bios(fullname, traits, age):
    try:
        # Pass descriptors alongside values
        data = gen.generate_profile({
            "name": fullname,
            "age": age,
            "traits": traits
        })

        required_keys = {
            "bio", "reputation", "values", "goal",
            "world", "notes", "short_term", "mid_term", "long_term"
        }
        if not required_keys.issubset(data.keys()):
            raise ValueError("Missing keys in generated data")

        return type("Bios", (object,), data)()
    except Exception as e:
        logging.error(f"Bio generation failed for {fullname}: {e}")
        return type("Bios", (object,), {
            "bio": "No bio available.",
            "reputation": "Unknown.",
            "goal": "None.",
            "values": "Unknown",
            "world": "Unknown",
            "notes": "",
            "short_term": "None.",
            "mid_term": "None.",
            "long_term": "None.",
        })()

def load_names(filepath: Path):
    try:
        with filepath.open("r", encoding="utf-8") as f:
            names = [line.strip() for line in f if line.strip()]
        if not names:
            raise ValueError(f"No names found in {filepath}")
        return names
    except Exception as e:
        logging.error(f"Failed to load {filepath}: {e}")
        return []

if __name__ == "__main__":
    try:
        times = int(input("How many characters to generate? "))
    except ValueError:
        print("Please enter a valid integer.")
        raise SystemExit(1)

    for _ in range(times):
        try:
            name, path = generate_character()
            print(f"Generated character: {name}")
            print(f"Saved to {path}")
        except Exception as e:
            logging.error(f"Character generation failed: {e}")
            print("Error: Check logs for details.")
