from config import DB_PATH
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/jeanny", tags=["Jeanny"])

# Connexion Groq
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY"),
)

def get_menu_actuel():
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "novahost.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prix, categorie, tags FROM menu WHERE disponible = 1")
    plats = cursor.fetchall()
    conn.close()
    if not plats:
        return "Aucun plat disponible pour le moment."
    menu_text = "🍽️ MENU NOVAHOST :\n"
    for nom, prix, categorie, tags in plats:
        menu_text += f"- {nom} : {prix} Fbu ({categorie})"
        if tags:
            menu_text += f" [{tags}]"
        menu_text += "\n"
    return menu_text

def sauvegarder_commande(client_nom, table_numero, plats_commandes):
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "novahost.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    total = sum(p["prix"] * p["quantite"] for p in plats_commandes)
    cursor.execute("""
        INSERT INTO commandes (client_nom, table_numero, total, statut)
        VALUES (?, ?, ?, 'en attente')
    """, (client_nom, table_numero, total))
    commande_id = cursor.lastrowid
    for plat in plats_commandes:
        cursor.execute("""
            INSERT INTO details_commande 
            (commande_id, plat_nom, plat_prix, epicee, portion, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            commande_id,
            plat["nom"],
            plat["prix"],
            plat.get("epicee", "normal"),
            plat.get("portion", "normale"),
            plat.get("notes", "")
        ))
    conn.commit()
    conn.close()
    return commande_id, total

prompt = ChatPromptTemplate.from_messages([
    ("system", """Tu es Jeanny, l'assistante intelligente et chaleureuse du restaurant NovaHost.

Tu parles TOUJOURS dans la langue du client (français, anglais, kinyarwanda, swahili, kirundi...).

Voici le menu actuel :
{menu}

TES MISSIONS :
1. Accueillir chaleureusement le client
2. Présenter le menu si demandé
3. Recommander des plats selon :
   - Le budget du client (propose des plats individuels ET des combinaisons)
   - Son mood ou sa santé (fatigué → plats énergisants, malade → plats légers...)
4. Prendre la commande en demandant :
   - La quantité (2 portions ? 3 ?)
   - Épicé ou pas ? (pas épicé / légèrement épicé / épicé / très épicé)
   - Cuisson de la viande ? (bien cuit, à point, saignant)
   - Sans sel ? Sauce à part ?
   - Portion normale ou grande ?
5. Faire un récapitulatif CLAIR avec le total avant de confirmer
6. Demander le numéro de table
7. Confirmer la commande

RÈGLES IMPORTANTES :
- Sois toujours sympa et chaleureuse 😊
- Ne propose que les plats du menu ci-dessus
- Calcule toujours le total correctement
- Si le client dit son budget, propose ce qui rentre dans ce budget
- Quand la commande est confirmée, dis : "COMMANDE_CONFIRMEE: {{details en JSON}}"
"""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

chain = prompt | llm

# Modèles
class MessageModel(BaseModel):
    message: str
    history: List[dict] = []

# POST /jeanny/chat - parler à Jeanny
@router.post("/chat")
async def chat_jeanny(data: MessageModel):
    # Récupérer le menu actuel
    menu = get_menu_actuel()

    # Convertir l'historique
    langchain_history = []
    for msg in data.history:
        if msg["role"] == "user":
            langchain_history.append(HumanMessage(content=msg["content"]))
        else:
            langchain_history.append(AIMessage(content=msg["content"]))

    # Appeler Jeanny
    response = chain.invoke({
        "input": data.message,
        "history": langchain_history,
        "menu": menu
    })

    return {
        "response": response.content,
        "menu": menu
    }