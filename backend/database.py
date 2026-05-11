
import sqlite3
import hashlib
from dotenv import load_dotenv
import os

load_dotenv()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()

    # Table menu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix REAL NOT NULL,
            categorie TEXT,
            tags TEXT,
            photo TEXT,
            disponible INTEGER DEFAULT 1
        )
    """)

    # Table users (staff)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            actif INTEGER DEFAULT 1,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table commandes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS commandes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_nom TEXT,
            total REAL,
            statut TEXT DEFAULT 'en attente',
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table details commande
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS details_commande (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            commande_id INTEGER,
            plat_nom TEXT,
            plat_prix REAL,
            epicee TEXT DEFAULT 'normal',
            cuisson TEXT,
            sans_sel INTEGER DEFAULT 0,
            sauce_apart INTEGER DEFAULT 0,
            portion TEXT DEFAULT 'normale',
            notes TEXT,
            statut TEXT DEFAULT 'en attente',
            FOREIGN KEY (commande_id) REFERENCES commandes(id)
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS commandes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_nom TEXT,
        table_numero INTEGER,
        total REAL,
        statut TEXT DEFAULT 'en attente',
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS commandes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_nom TEXT,
        table_numero INTEGER,
        total REAL,
        statut TEXT DEFAULT 'en attente',
        pris_en_charge_par TEXT DEFAULT NULL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Créer le gérant depuis .env
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password = os.getenv("ADMIN_PASSWORD")

    cursor.execute("""
        INSERT OR IGNORE INTO users (nom, username, password, role)
        VALUES (?, ?, ?, ?)
    """, ("Gérant Principal", admin_username, hash_password(admin_password), "gerant"))

    conn.commit()
    conn.close()
    print("✅ Base de données NovaHost mise à jour !")

def get_menu():
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prix, categorie, tags FROM menu WHERE disponible = 1")
    plats = cursor.fetchall()
    conn.close()
    return plats

def get_user(username, password):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nom, username, role FROM users 
        WHERE username = ? AND password = ? AND actif = 1
    """, (username, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    return user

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
        return True
    except:
        conn.close()
        return False

def get_commandes(statut=None):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    if statut:
        cursor.execute("""
            SELECT c.id, c.client_nom, c.total, c.statut, c.date,
            GROUP_CONCAT(d.plat_nom || ' (' || d.epicee || ')') as plats
            FROM commandes c
            LEFT JOIN details_commande d ON c.id = d.commande_id
            WHERE c.statut = ?
            GROUP BY c.id
            ORDER BY c.date DESC
        """, (statut,))
    else:
        cursor.execute("""
            SELECT c.id, c.client_nom, c.total, c.statut, c.date,
            GROUP_CONCAT(d.plat_nom || ' (' || d.epicee || ')') as plats
            FROM commandes c
            LEFT JOIN details_commande d ON c.id = d.commande_id
            GROUP BY c.id
            ORDER BY c.date DESC
        """)
    commandes = cursor.fetchall()
    conn.close()
    return commandes

def update_statut_commande(commande_id, statut):
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE commandes SET statut = ? WHERE id = ?", (statut, commande_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()