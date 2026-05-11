from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import sys
import os

from auth import login, ajouter_user, get_all_users, changer_password
from security import create_access_token, verify_token, gerant_only

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

router = APIRouter(prefix="/staff", tags=["Staff"])

# Modèles
class LoginModel(BaseModel):
    username: str
    password: str

class StaffModel(BaseModel):
    nom: str
    username: str
    password: str
    role: str

class PasswordModel(BaseModel):
    username: str
    ancien_password: str
    nouveau_password: str

# POST /staff/login - connexion (pas besoin de token)
@router.post("/login")
async def staff_login(data: LoginModel):
    user = login(data.username, data.password)
    if user:
        # Créer le token JWT
        token = create_access_token({
            "sub": user[2],    # username
            "role": user[3],   # role
            "nom": user[1]     # nom
        })
        return {
            "success": True,
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user[0],
                "nom": user[1],
                "username": user[2],
                "role": user[3]
            }
        }
    raise HTTPException(status_code=401, detail="❌ Username ou mot de passe incorrect !")

# POST /staff/ajouter - gérant seulement ✅
@router.post("/ajouter")
async def ajouter_staff(data: StaffModel, current_user: dict = Depends(gerant_only)):
    success, message = ajouter_user(data.nom, data.username, data.password, data.role)
    if success:
        return {"success": True, "message": message}
    raise HTTPException(status_code=400, detail=message)

# GET /staff - gérant seulement ✅
@router.get("/")
async def voir_staff(current_user: dict = Depends(gerant_only)):
    users = get_all_users()
    return {"staff": [
        {
            "id": u[0],
            "nom": u[1],
            "username": u[2],
            "role": u[3],
            "actif": u[4]
        } for u in users
    ]}

# PUT /staff/password - staff connecté seulement ✅
@router.put("/password")
async def modifier_password(data: PasswordModel, current_user: dict = Depends(verify_token)):
    success, message = changer_password(
        data.username,
        data.ancien_password,
        data.nouveau_password
    )
    if success:
        return {"success": True, "message": message}
    raise HTTPException(status_code=400, detail=message)