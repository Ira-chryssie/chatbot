from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from database import init_db
from routes.menu import router as menu_router
from routes.staff import router as staff_router
from routes.commandes import router as commandes_router
from routes.jeanny import router as jeanny_router
import os

ENV = os.getenv("ENVIRONMENT", "development")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("✅ NovaHost API démarrée !")
    yield

app = FastAPI(
    title="NovaHost API",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
)

# CORS en premier !
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(menu_router)
app.include_router(staff_router)
app.include_router(commandes_router)
app.include_router(jeanny_router)

# Fichiers statiques et templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/admin/login")
async def admin_login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/")
async def root():
    return {"message": "Bienvenue sur NovaHost API ! 🏨"}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/admin/dashboard")
async def admin_dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")

@app.get("/admin/cuisine")
async def admin_cuisine(request: Request):
    return templates.TemplateResponse(request=request, name="cuisine.html")

@app.get("/admin/cuisine")
async def admin_cuisine(request: Request):
    return templates.TemplateResponse(request=request, name="cuisine.html")

@app.get("/admin/serveur")
async def admin_serveur(request: Request):
    return templates.TemplateResponse(request=request, name="serveur.html")

@app.get("/admin/caissier")
async def admin_caissier(request: Request):
    return templates.TemplateResponse(request=request, name="caissier.html")