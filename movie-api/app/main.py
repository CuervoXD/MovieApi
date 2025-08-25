from fastapi import FastAPI
from app.routers import users, movies, likes
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Movie API",
    description="API para gestión de usuarios, películas y likes",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(users.router)
app.include_router(movies.router)
app.include_router(likes.router)

@app.get("/")
async def root():
    return {"message": "Movie API está funcionando correctamente"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}