"""photos.py: borrow the credited car photos from the sister project, Chassis Code.

Nothing is copied into this repo. If ~/chassis-code isn't there, the app simply shows no photo.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

CHASSIS = Path.home() / "chassis-code" / "docs"


@lru_cache(maxsize=1)
def library():
    path = CHASSIS / "data" / "cars.json"
    return json.loads(path.read_text()) if path.exists() else {"cars": [], "credits": {}}


def shot(car: dict, generation: dict) -> dict | None:
    key = generation.get("photo")
    credit = library()["credits"].get(key)
    if not key or not credit:
        return None
    return {"url": f"photos/{key}.webp", "by": credit["by"], "licence": credit["licence"],
            "page": credit["page"], "code": generation.get("code", "")}


def for_used_car(brand: str, model: str, built: int) -> dict | None:
    """The photo of the generation that was on sale in the year this car was built."""
    names = {model, f"{model} Series"}
    if model == "GL-Class":
        names.add("GLS")
    car = next((c for c in library()["cars"] if c["brand"] == brand and c["name"] in names), None)
    if not car:
        return None
    started = [(int(m[0]), g) for g in car["generations"] if (m := re.search(r"(?:19|20)\d\d", g.get("years", "")))]
    older = [(y, g) for y, g in started if y <= built]
    if not older:
        return None
    return shot(car, max(older, key=lambda x: x[0])[1])
