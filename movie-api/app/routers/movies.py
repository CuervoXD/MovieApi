
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from app.models import Movie
from app.database import get_supabase_client
from supabase import Client

router = APIRouter(prefix="/movies", tags=["movies"])


# Paginación en listado de películas
@router.get("/", response_model=List[Movie])
async def get_all_movies(
    genre: Optional[str] = Query(None, description="Filtrar por género"),
    min_rating: Optional[float] = Query(None, description="Rating mínimo"),
    max_rating: Optional[float] = Query(None, description="Rating máximo"),
    limit: int = Query(20, ge=1, le=100, description="Cantidad máxima de resultados"),
    offset: int = Query(0, ge=0, description="Número de resultados a saltar"),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("movies").select("*")
        if genre:
            query = query.eq("genre", genre)
        if min_rating is not None:
            query = query.gte("rating", min_rating)
        if max_rating is not None:
            query = query.lte("rating", max_rating)
        query = query.range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Películas obtenidas correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener películas: {str(e)}")


@router.get("/{movie_id}", response_model=Movie)
async def get_movie(movie_id: int, supabase: Client = Depends(get_supabase_client)):
    try:
        response = supabase.table("movies").select("*").eq("id", movie_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Película no encontrada")
        return {"data": response.data[0], "message": "Película obtenida correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener película: {str(e)}")


@router.post("/", response_model=Movie)
async def create_movie(movie: Movie, supabase: Client = Depends(get_supabase_client)):
    try:
        response = supabase.table("movies").insert({
            "title": movie.title,
            "genre": movie.genre,
            "rating": movie.rating
        }).execute()
        if response.data:
            return {"data": response.data[0], "message": "Película creada correctamente"}
        raise HTTPException(status_code=500, detail="Error al crear película")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear película: {str(e)}")


@router.get("/genre/{genre}", response_model=List[Movie])
async def get_movies_by_genre(
    genre: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("movies").select("*").eq("genre", genre).range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Películas por género obtenidas correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener películas por género: {str(e)}")