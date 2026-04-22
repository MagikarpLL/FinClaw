"""问卷加载器"""
from pathlib import Path
from typing import Any

import yaml


BASE_DIR = Path(__file__).parent.parent.parent / "resources" / "questionnaires"


def load_questionnaire(name: str) -> dict[str, Any]:
    path = BASE_DIR / f"{name}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Questionnaire not found: {name}")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_all_questionnaires() -> dict[str, dict[str, Any]]:
    questionnaires = {}
    for path in BASE_DIR.glob("*.yaml"):
        name = path.stem
        questionnaires[name] = load_questionnaire(name)
    return questionnaires


def get_questionnaire_names() -> list[str]:
    return [p.stem for p in BASE_DIR.glob("*.yaml")]
