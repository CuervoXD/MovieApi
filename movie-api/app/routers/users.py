
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
from app.models import User
from app.database import get_supabase_client
from supabase import Client

router = APIRouter(prefix="/users", tags=["users"])


# Paginación en listado de usuarios
@router.get("/", response_model=List[User])
async def get_all_users(
    limit: int = Query(20, ge=1, le=100, description="Cantidad máxima de resultados"),
    offset: int = Query(0, ge=0, description="Número de resultados a saltar"),
    supabase: Client = Depends(get_supabase_client)
):
    try:
        query = supabase.table("users").select("*").range(offset, offset + limit - 1)
        response = query.execute()
        return {"data": response.data, "message": "Usuarios obtenidos correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener usuarios: {str(e)}")


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, supabase: Client = Depends(get_supabase_client)):
    try:
        response = supabase.table("users").select("*").eq("id", user_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return {"data": response.data[0], "message": "Usuario obtenido correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener usuario: {str(e)}")


@router.post("/", response_model=User)
async def create_user(user: User, supabase: Client = Depends(get_supabase_client)):
    try:
        # Verificar si el username ya existe
        existing_user = supabase.table("users").select("*").eq("username", user.username).execute()
        if existing_user.data:
            raise HTTPException(status_code=400, detail="El username ya existe")
        response = supabase.table("users").insert({
            "username": user.username
        }).execute()
        if response.data:
            return {"data": response.data[0], "message": "Usuario creado correctamente"}
        raise HTTPException(status_code=500, detail="Error al crear usuario")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear usuario: {str(e)}")


@router.delete("/{user_id}")
async def delete_user(user_id: int, supabase: Client = Depends(get_supabase_client)):
    try:
        # Verificar si el usuario existe
        user_response = supabase.table("users").select("*").eq("id", user_id).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        # Eliminar likes asociados al usuario
        supabase.table("user_likes").delete().eq("user_id", user_id).execute()
        # Eliminar usuario
        supabase.table("users").delete().eq("id", user_id).execute()
        return {"data": user_id, "message": "Usuario eliminado correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar usuario: {str(e)}")