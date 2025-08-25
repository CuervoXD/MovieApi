
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from app.models import UserLike, UserLikeCreate, UserLikeUpdate
from app.database import get_supabase_client
from supabase import Client

router = APIRouter(prefix="/likes", tags=["likes"])


# Paginación en listado de likes
@router.get("/", response_model=List[UserLike])
async def get_all_likes(
    limit: int = Query(20, ge=1, le=100, description="Cantidad máxima de resultados"),
    offset: int = Query(0, ge=0, description="Número de resultados a saltar"),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("user_likes").select("*").range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Likes obtenidos correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener likes: {str(e)}")


@router.get("/user/{user_id}", response_model=List[UserLike])
async def get_user_likes(
    user_id: int,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("user_likes").select("*").eq("user_id", user_id).range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Likes del usuario obtenidos correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener likes del usuario: {str(e)}")


@router.get("/movie/{movie_id}", response_model=List[UserLike])
async def get_movie_likes(
    movie_id: int,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("user_likes").select("*").eq("movie_id", movie_id).range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Likes de la película obtenidos correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener likes de la película: {str(e)}")

# Endpoint para contar likes de una película
@router.get("/movie/{movie_id}/count")
async def count_movie_likes(movie_id: int, supabase: Client = Depends(get_supabase_client)):
    try:
        response = supabase.table("user_likes").select("liked").eq("movie_id", movie_id).eq("liked", True).execute()
        count = len(response.data)
        return {"movie_id": movie_id, "likes_count": count, "message": "Conteo de likes obtenido correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al contar likes de la película: {str(e)}")


@router.post("/", response_model=UserLike)
async def create_like(like: UserLikeCreate, supabase: Client = Depends(get_supabase_client)):
    try:
        # Verificar si el usuario existe
        user_response = supabase.table("users").select("*").eq("id", like.user_id).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        # Verificar si la película existe
        movie_response = supabase.table("movies").select("*").eq("id", like.movie_id).execute()
        if not movie_response.data:
            raise HTTPException(status_code=404, detail="Película no encontrada")
        # Verificar si ya existe un like
        existing_like = supabase.table("user_likes").select("*").eq("user_id", like.user_id).eq("movie_id", like.movie_id).execute()
        if existing_like.data:
            # Actualizar like existente
            response = supabase.table("user_likes").update({
                "liked": like.liked
            }).eq("user_id", like.user_id).eq("movie_id", like.movie_id).execute()
            action = "actualizado"
        else:
            # Crear nuevo like
            response = supabase.table("user_likes").insert({
                "user_id": like.user_id,
                "movie_id": like.movie_id,
                "liked": like.liked
            }).execute()
            action = "creado"
        if response.data:
            return {"data": response.data[0], "message": f"Like {action} correctamente"}
        raise HTTPException(status_code=500, detail="Error al crear/actualizar like")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear/actualizar like: {str(e)}")


@router.delete("/{like_id}")
async def delete_like(like_id: int, supabase: Client = Depends(get_supabase_client)):
    try:
        response = supabase.table("user_likes").delete().eq("id", like_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Like no encontrado")
        return {"data": response.data, "message": "Like eliminado correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar like: {str(e)}")