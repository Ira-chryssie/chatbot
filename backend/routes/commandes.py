from config import DB_PATH
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from security import verify_token, gerant_only, cuisinier_only, serveur_only, caissier_only

router = APIRouter(prefix="/commandes", tags=["Commandes"])

class DetailCommande(BaseModel):
    plat_nom: str
    plat_prix: float
    quantite: int = 1
    epicee: str = "normal"
    cuisson: Optional[str] = None
    sans_sel: bool = False
    sauce_apart: bool = False
    portion: str = "normale"
    notes: Optional[str] = None

class CommandeModel(BaseModel):
    client_nom: str
    table_numero: Optional[int] = None
    details: List[DetailCommande]

@router.post("/")
async def creer_commande(commande: CommandeModel):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    total = sum(d.plat_prix * d.quantite for d in commande.details)
    cursor.execute("""
        INSERT INTO commandes (client_nom, table_numero, total, statut)
        VALUES (?, ?, ?, 'en attente')
    """, (commande.client_nom, commande.table_numero, total))
    commande_id = cursor.lastrowid
    for detail in commande.details:
        for _ in range(detail.quantite):
            cursor.execute("""
                INSERT INTO details_commande 
                (commande_id, plat_nom, plat_prix, epicee, cuisson, sans_sel, sauce_apart, portion, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                commande_id, detail.plat_nom, detail.plat_prix,
                detail.epicee, detail.cuisson,
                1 if detail.sans_sel else 0,
                1 if detail.sauce_apart else 0,
                detail.portion, detail.notes
            ))
    conn.commit()
    conn.close()
    return {
        "success": True,
        "commande_id": commande_id,
        "total": total,
        "message": f"✅ Commande #{commande_id} créée ! Total: {total} Fbu"
    }

@router.get("/")
async def voir_commandes(current_user: dict = Depends(gerant_only)):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.client_nom, c.table_numero, c.total, c.statut, c.date,
        GROUP_CONCAT(d.plat_nom || ' (' || d.epicee || ')') as plats
        FROM commandes c
        LEFT JOIN details_commande d ON c.id = d.commande_id
        GROUP BY c.id
        ORDER BY c.date DESC
    """)
    commandes = cursor.fetchall()
    conn.close()
    return {"commandes": [
        {
            "id": c[0], "client_nom": c[1], "table_numero": c[2],
            "total": c[3], "statut": c[4], "date": c[5], "plats": c[6]
        } for c in commandes
    ]}

@router.get("/cuisine")
async def commandes_cuisine(current_user: dict = Depends(cuisinier_only)):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.client_nom, c.table_numero, c.date, c.pris_en_charge_par,
        GROUP_CONCAT(d.plat_nom || ' (' || d.epicee || 
        CASE WHEN d.sans_sel = 1 THEN ', sans sel' ELSE '' END ||
        CASE WHEN d.sauce_apart = 1 THEN ', sauce à part' ELSE '' END ||
        ')') as plats
        FROM commandes c
        LEFT JOIN details_commande d ON c.id = d.commande_id
        WHERE c.statut = 'en attente'
        GROUP BY c.id
        ORDER BY c.date ASC
    """)
    commandes = cursor.fetchall()
    conn.close()
    return {"commandes": [
        {
            "id": c[0], "client_nom": c[1], "table_numero": c[2],
            "date": c[3], "pris_en_charge_par": c[4], "plats": c[5]
        } for c in commandes
    ]}

@router.get("/serveur")
async def commandes_serveur(current_user: dict = Depends(serveur_only)):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.client_nom, c.table_numero, c.date,
        GROUP_CONCAT(d.plat_nom) as plats
        FROM commandes c
        LEFT JOIN details_commande d ON c.id = d.commande_id
        WHERE c.statut = 'prête'
        GROUP BY c.id
        ORDER BY c.date ASC
    """)
    commandes = cursor.fetchall()
    conn.close()
    return {"commandes": [
        {
            "id": c[0], "client_nom": c[1], "table_numero": c[2],
            "date": c[3], "plats": c[4]
        } for c in commandes
    ]}

@router.get("/caissier")
async def commandes_caissier(current_user: dict = Depends(caissier_only)):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, c.client_nom, c.table_numero, c.total, c.date,
        GROUP_CONCAT(d.plat_nom) as plats
        FROM commandes c
        LEFT JOIN details_commande d ON c.id = d.commande_id
        WHERE c.statut = 'servie'
        GROUP BY c.id
        ORDER BY c.date ASC
    """)
    commandes = cursor.fetchall()
    conn.close()
    return {"commandes": [
        {
            "id": c[0], "client_nom": c[1], "table_numero": c[2],
            "total": c[3], "date": c[4], "plats": c[5]
        } for c in commandes
    ]}

@router.put("/{commande_id}/statut")
async def update_statut(
    commande_id: int,
    statut: str,
    current_user: dict = Depends(verify_token)
):
    statuts_valides = ["en attente", "prête", "servie", "payée"]
    if statut not in statuts_valides:
        raise HTTPException(status_code=400, detail=f"❌ Statut invalide !")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE commandes SET statut = ? WHERE id = ?", (statut, commande_id))
    conn.commit()
    conn.close()
    return {"success": True, "message": f"✅ Commande #{commande_id} → {statut}"}

@router.put("/{commande_id}/prendre")
async def prendre_commande(commande_id: int, current_user: dict = Depends(cuisinier_only)):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT pris_en_charge_par FROM commandes WHERE id = ?", (commande_id,))
    commande = cursor.fetchone()
    if commande and commande[0]:
        conn.close()
        raise HTTPException(status_code=400, detail=f"❌ Déjà prise en charge par {commande[0]} !")
    cursor.execute("""
        UPDATE commandes SET pris_en_charge_par = ? 
        WHERE id = ?
    """, (current_user["username"], commande_id))
    conn.commit()
    conn.close()
    return {"success": True, "message": "✅ Commande prise en charge !"}