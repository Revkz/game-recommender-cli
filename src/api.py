from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from pydantic import BaseModel, Field
from src.storage import load_games, save_games, get_stats, delete_game
from src.engine import find_recommendations, get_all_tags

class GameCreate(BaseModel):
    title: str = Field(min_length=1)
    tags: list[str] = Field(min_length=1)
    rating: float = Field(ge=0.0, le=10.0)

class RecommendRequest(BaseModel):
    likes: list[str] = Field(min_length=1)
    dislikes: list[str] = []
    min_rating: float = Field(default =0.0, ge=0.0, le=10.0)

app = FastAPI(title="Game Recommender API")
INDEX_FILE = Path(__file__).resolve().parent.parent / "static" / "index.html"

@app.get("/")
def root():
    return FileResponse(INDEX_FILE)

@app.get("/stats")
def read_stats():
    count, avg_rating = get_stats()
    return {"total_game": count, "average_rating": avg_rating}

@app.get("/games")
def list_games():
     db = load_games()
     return {"games": db, "available_tags": sorted(get_all_tags(db))}

@app.post("/recommendations")
def recommend_games(req: RecommendRequest):
    db = load_games()
    likes_set = {tag.lower() for tag in req.likes}
    dislikes_set = {tag.lower() for tag in req.dislikes}
    results = find_recommendations(db, likes_set, dislikes_set, req.min_rating)
    return {"count": len(results), "recommendations": results}

@app.post("/games", status_code=201)
def create_game(game: GameCreate):
    db = load_games()
    if any (g["title"].lower() == game.title.strip().lower() for g in db):
        raise HTTPException(status_code=400, detail="Игра с таким названием уже существует")
    db.append({"title": game.title.strip(), "tags": game.tags, "rating": game.rating})
    save_games(db)
    return {"message": f"Игра <<{game.title.strip()}>> добавлена"}

@app.delete("/games/{title}")
def remove_game(title: str):
    if not delete_game(title):
       raise HTTPException(status_code =404, detail="Игра не найдена")
    return {"message": f"Игра <<{title}>> удалена"}
