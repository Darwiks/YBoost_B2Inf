from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

import auth
import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Recettes du monde")
app.include_router(auth.router)


@app.post("/recipes", response_model=schemas.RecipeOut)
def create_recipe(
    recipe: schemas.RecipeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    new_recipe = models.Recipe(**recipe.model_dump())
    db.add(new_recipe)
    db.commit()
    db.refresh(new_recipe)
    return new_recipe


@app.get("/recipes", response_model=list[schemas.RecipeOut])
def list_recipes(
    q: str | None = None,
    country: str | None = None,
    dish_type: str | None = None,
    diet: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.Recipe)

    # Recherche texte : le mot peut être dans le nom, les ingrédients ou le pays
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(
                models.Recipe.name.ilike(pattern),
                models.Recipe.ingredients.ilike(pattern),
                models.Recipe.country.ilike(pattern),
            )
        )

    # Filtres : chacun est optionnel et ils se cumulent (ET)
    if country:
        query = query.filter(models.Recipe.country.ilike(country))
    if dish_type:
        query = query.filter(models.Recipe.dish_type.ilike(dish_type))
    if diet:
        query = query.filter(models.Recipe.diet.ilike(diet))

    return query.all()


@app.get("/recipes/{recipe_id}", response_model=schemas.RecipeOut)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recette introuvable")
    return recipe


@app.put("/recipes/{recipe_id}", response_model=schemas.RecipeOut)
def update_recipe(
    recipe_id: int,
    data: schemas.RecipeCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recette introuvable")
    for field, value in data.model_dump().items():
        setattr(recipe, field, value)
    db.commit()
    db.refresh(recipe)
    return recipe


@app.delete("/recipes/{recipe_id}", status_code=204)
def delete_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recette introuvable")
    db.delete(recipe)
    db.commit()