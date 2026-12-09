import json
from pathlib import Path

import models
from database import Base, SessionLocal, engine

DATA_FILE = Path(__file__).parent / "data" / "recipes.json"


def seed():
    # Crée les tables si elles n'existent pas encore
    Base.metadata.create_all(bind=engine)

    with open(DATA_FILE, encoding="utf-8") as f:
        recipes = json.load(f)

    db = SessionLocal()
    try:
        added = 0
        for data in recipes:
            # On saute les recettes déjà présentes (le script peut être relancé)
            exists = db.query(models.Recipe).filter(models.Recipe.name == data["name"]).first()
            if exists:
                continue
            db.add(models.Recipe(**data))
            added += 1
        db.commit()
        print(f"{added} recette(s) ajoutée(s), {len(recipes) - added} déjà présente(s).")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
