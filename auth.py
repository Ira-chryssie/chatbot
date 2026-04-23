import sqlite3
import hashlib
from datetime import datetime, timedelta

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login(username, password):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nom, username, role FROM users 
        WHERE username = ? AND password = ? AND actif = 1
    """, (username, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    return user

def get_all_users():
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, nom, username, role, actif FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

def ajouter_user(nom, username, password, role):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (nom, username, password, role)
            VALUES (?, ?, ?, ?)
        """, (nom, username, hash_password(password), role))
        conn.commit()
        conn.close()
        return True, "✅ Staff ajouté avec succès !"
    except Exception as e:
        conn.close()
        return False, "⚠️ Ce username existe déjà !"

def supprimer_user(user_id):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET actif = 0 WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

def changer_password(username, ancien_mdp, nouveau_mdp):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id FROM users 
        WHERE username = ? AND password = ?
    """, (username, hash_password(ancien_mdp)))
    user = cursor.fetchone()
    if user:
        cursor.execute("""
            UPDATE users SET password = ? WHERE username = ?
        """, (hash_password(nouveau_mdp), username))
        conn.commit()
        conn.close()
        return True, "✅ Mot de passe changé !"
    conn.close()
    return False, "⚠️ Ancien mot de passe incorrect !"