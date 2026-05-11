from config import DB_PATH
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag import charger_menu_dans_chroma

router = APIRouter(prefix="/menu", tags=["Menu"])

# Modèle d'un plat
class Plat(BaseModel):
    nom: str
    prix: float
    categorie: str
    tags: Optional[str] = None
    photo: Optional[str] = None

class PlatUpdate(BaseModel):
    nom: Optional[str] = None
    prix: Optional[float] = None
    categorie: Optional[str] = None
    tags: Optional[str] = None
    disponible: Optional[int] = None

# GET /menu - voir tous les plats
@router.get("/")
async def get_menu():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nom, prix, categorie, tags, disponible FROM menu")
    plats = cursor.fetchall()
    conn.close()
    return {"menu": [
        {
            "id": p[0],
            "nom": p[1],
            "prix": p[2],
            "categorie": p[3],
            "tags": p[4],
            "disponible": p[5]
        } for p in plats
    ]}

# POST /menu - ajouter un plat
@router.post("/")
async def ajouter_plat(plat: Plat):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO menu (nom, prix, categorie, tags, photo) VALUES (?, ?, ?, ?, ?)",
        (plat.nom, plat.prix, plat.categorie, plat.tags, plat.photo)
    )
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return {"message": f"✅ '{plat.nom}' ajouté avec succès !"}

# PUT /menu/{id} - modifier un plat
@router.put("/{plat_id}")
async def modifier_plat(plat_id: int, plat: PlatUpdate):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if plat.nom:
        cursor.execute("UPDATE menu SET nom = ? WHERE id = ?", (plat.nom, plat_id))
    if plat.prix:
        cursor.execute("UPDATE menu SET prix = ? WHERE id = ?", (plat.prix, plat_id))
    if plat.categorie:
        cursor.execute("UPDATE menu SET categorie = ? WHERE id = ?", (plat.categorie, plat_id))
    if plat.disponible is not None:
        cursor.execute("UPDATE menu SET disponible = ? WHERE id = ?", (plat.disponible, plat_id))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return {"message": f"✅ Plat #{plat_id} modifié !"}

# DELETE /menu/{id} - supprimer un plat
@router.delete("/{plat_id}")
async def supprimer_plat(plat_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM menu WHERE id = ?", (plat_id,))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return {"message": f"🗑️ Plat #{plat_id} supprimé !"}