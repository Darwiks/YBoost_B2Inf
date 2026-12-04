from pydantic import BaseModel

class RecipeCreate(BaseModel):
    name: str
    ingredients: str
    steps: str
    country: str
    dish_type: str
    diet: str | None = None

class RecipeOut(RecipeCreate):
    id: int

    class Config:
        from_attributes = True

from pydantic import BaseModel, ConfigDict

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str