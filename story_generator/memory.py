import json
from pathlib import Path
from typing import Dict
from collections import Counter

MEMORY_FILE = "story_preferences.json"


def load_preferences() -> Dict:
    """Loads user preferences from the JSON file."""
    default_prefs = {"favorite_categories": [], "story_count": 0}
    if Path(MEMORY_FILE).exists():
        try:
            with open(MEMORY_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {MEMORY_FILE} is corrupted. Resetting preferences.")
    return default_prefs


def save_preferences(prefs: Dict):
    """Saves user preferences to the JSON file."""
    with open(MEMORY_FILE, "w") as f:
        json.dump(prefs, f, indent=2)


def update_preferences(category: str, prefs: Dict) -> Dict:
    """Updates and saves preferences after a successful story generation."""
    prefs["story_count"] += 1
    prefs["favorite_categories"].append(category)
    save_preferences(prefs)
    return prefs


def get_personalization_context(prefs: Dict) -> str:
    """
    Generates the text snippet detailing user history for the LLM prompt.
    This version emphasizes style familiarity while demanding plot novelty.
    """
    if prefs["story_count"] == 0:
        return ""

    story_count = prefs["story_count"]
    category_counts = Counter(prefs["favorite_categories"])
    most_common_category = category_counts.most_common(1)[0][0] if category_counts else "no specific theme"

    return f"""
    **User History Summary:** This user has heard {story_count} stories before, and they frequently enjoy the **{most_common_category}** theme.

    **CRITICAL INSTRUCTION FOR NOVELTY:** You must use the user's input for the *subject* of the story (e.g., 'mom', 'princess'). DO NOT simply reuse a past setting or subject (like a garden or flower) just because the user enjoys the '{most_common_category}' category.

    Instead, apply the **style and conventions** of the '{most_common_category}' theme (e.g., gentle wonder for Fantasy, clear moral for Everyday Life) to the *new subject* requested by the user.
    """