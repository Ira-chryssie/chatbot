import gradio as gr
from auth import login
from database import init_db
import os
from dotenv import load_dotenv

load_dotenv()
init_db()

# Session
session = {"user": None}

def connexion(username, password):
    user = login(username, password)
    if user:
        session["user"] = {
            "id": user[0],
            "nom": user[1],
            "username": user[2],
            "role": user[3]
        }
        role = user[3]
        nom = user[1]
        return (
            f"✅ Bienvenue {nom} ! ({role})",
            gr.update(visible=False),
            gr.update(visible=True if role == "gerant" else False),
            gr.update(visible=True if role == "cuisinier" else False),
            gr.update(visible=True if role == "serveur" else False),
            gr.update(visible=True if role == "caissier" else False),
        )
    else:
        return (
            "⚠️ Username ou mot de passe incorrect !",
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
        )

def deconnexion():
    session["user"] = None
    return (
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
    )

with gr.Blocks(title="NovaHost") as app:
    gr.Markdown("# 🏨 NovaHost")

    # Page connexion
    with gr.Column(visible=True) as login_page:
        gr.Markdown("## 🔐 Connexion Staff")
        username = gr.Textbox(label="Username", placeholder="Ton username")
        password = gr.Textbox(label="Mot de passe", type="password")
        btn_login = gr.Button("Se connecter", variant="primary")
        msg = gr.Textbox(label="")

    # Dashboard Gérant
    with gr.Column(visible=False) as dashboard_gerant:
        gr.Markdown("## 👑 Dashboard Gérant")
        btn_logout_gerant = gr.Button("🚪 Se déconnecter", variant="stop")
        with gr.Tabs():
            with gr.Tab("👥 Gérer le staff"):
                gr.Markdown("### ➕ Ajouter un staff")
                with gr.Row():
                    staff_nom = gr.Textbox(label="Nom complet")
                    staff_username = gr.Textbox(label="Username")
                with gr.Row():
                    staff_password = gr.Textbox(label="Mot de passe", type="password")
                    staff_role = gr.Dropdown(
                        choices=["cuisinier", "serveur", "caissier"],
                        label="Rôle"
                    )
                btn_ajouter_staff = gr.Button("➕ Ajouter", variant="primary")
                res_staff = gr.Textbox(label="Résultat")

                gr.Markdown("### 👥 Staff actuel")
                btn_voir_staff = gr.Button("🔄 Actualiser")
                staff_liste = gr.Markdown()

            with gr.Tab("🍽️ Gérer le menu"):
                gr.Markdown("### ➕ Ajouter un plat")
                with gr.Row():
                    plat_nom = gr.Textbox(label="Nom du plat *", placeholder="Ex: Riz au poulet")
                    plat_prix = gr.Number(label="Prix (Fbu) *", value=500, step=500)
                with gr.Row():
                    plat_categorie = gr.Dropdown(
                        choices=["Plats", "Boissons", "Desserts", "Accompagnements"],
                        label="Catégorie *"
                    )
                    plat_tags = gr.CheckboxGroup(
                        choices=["⭐ Recommandé", "🌶️ Épicé", "🥗 Végétarien", "🔥 Populaire", "🆕 Nouveau"],
                        label="Tags"
                    )
                plat_photo = gr.Image(label="📸 Photo (optionnelle)", type="filepath")
                btn_ajouter_plat = gr.Button("➕ Ajouter le plat", variant="primary")
                res_plat = gr.Textbox(label="Résultat")

            with gr.Tab("📋 Commandes"):
                btn_voir_commandes = gr.Button("🔄 Actualiser")
                commandes_gerant = gr.Markdown()

    # Dashboard Cuisinier
    with gr.Column(visible=False) as dashboard_cuisinier:
        gr.Markdown("## 👨‍🍳 Dashboard Cuisinier")
        btn_logout_cuisinier = gr.Button("🚪 Se déconnecter", variant="stop")
        gr.Markdown("### 🔔 Commandes en attente")
        btn_refresh_cuisinier = gr.Button("🔄 Actualiser")
        commandes_cuisinier = gr.Markdown()
        commande_id_pret = gr.Number(label="ID Commande prête", step=1)
        btn_pret = gr.Button("✅ Commande prête !", variant="primary")
        res_cuisinier = gr.Textbox(label="")

    # Dashboard Serveur
    with gr.Column(visible=False) as dashboard_serveur:
        gr.Markdown("## 🍽️ Dashboard Serveur")
        btn_logout_serveur = gr.Button("🚪 Se déconnecter", variant="stop")
        gr.Markdown("### ✅ Commandes prêtes à servir")
        btn_refresh_serveur = gr.Button("🔄 Actualiser")
        commandes_serveur = gr.Markdown()
        commande_id_servi = gr.Number(label="ID Commande servie", step=1)
        btn_servi = gr.Button("✅ Commande servie !", variant="primary")
        res_serveur = gr.Textbox(label="")

    # Dashboard Caissier
    with gr.Column(visible=False) as dashboard_caissier:
        gr.Markdown("## 💰 Dashboard Caissier")
        btn_logout_caissier = gr.Button("🚪 Se déconnecter", variant="stop")
        gr.Markdown("### 💰 Commandes à encaisser")
        btn_refresh_caissier = gr.Button("🔄 Actualiser")
        commandes_caissier = gr.Markdown()
        commande_id_paye = gr.Number(label="ID Commande payée", step=1)
        btn_paye = gr.Button("✅ Payé !", variant="primary")
        res_caissier = gr.Textbox(label="")

    # Fonctions
    def ajouter_staff(nom, username, password, role):
        from auth import ajouter_user
        if not nom or not username or not password or not role:
            return "⚠️ Remplis tous les champs !"
        success, msg = ajouter_user(nom, username, password, role)
        return msg

    def voir_staff():
        from auth import get_all_users
        users = get_all_users()
        if not users:
            return "⚠️ Aucun staff !"
        res = "| ID | Nom | Username | Rôle | Statut |\n|---|---|---|---|---|\n"
        for id, nom, username, role, actif in users:
            statut = "✅ Actif" if actif else "🔴 Inactif"
            res += f"| {id} | {nom} | {username} | {role} | {statut} |\n"
        return res

    def ajouter_plat_fn(nom, prix, categorie, tags, photo):
        from rag import charger_menu_dans_chroma
        import sqlite3, shutil, os
        if not nom or not prix or not categorie:
            return "⚠️ Remplis les champs obligatoires !", nom, prix, categorie, tags, photo
        photo_path = None
        if photo:
            os.makedirs("photos", exist_ok=True)
            photo_path = f"photos/{nom.replace(' ', '_')}.jpg"
            shutil.copy(photo, photo_path)
        tags_texte = ", ".join(tags) if tags else ""
        conn = sqlite3.connect("novahost.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO menu (nom, prix, categorie, tags, photo) VALUES (?, ?, ?, ?, ?)",
            (nom, float(prix), categorie, tags_texte, photo_path)
        )
        conn.commit()
        conn.close()
        charger_menu_dans_chroma()
        return f"✅ '{nom}' ajouté !", "", None, None, None, None

    def voir_commandes_fn(statut=None):
        from database import get_commandes
        commandes = get_commandes(statut)
        if not commandes:
            return "⚠️ Aucune commande !"
        res = ""
        for id, client, total, statut, date, plats in commandes:
            res += f"### 🔔 Commande #{id}\n"
            res += f"👤 **Client :** {client}\n"
            res += f"🍽️ **Plats :** {plats}\n"
            res += f"💰 **Total :** {total} Fbu\n"
            res += f"📌 **Statut :** {statut}\n"
            res += f"🕐 **Date :** {date}\n"
            res += "---\n"
        return res

    def marquer_pret(commande_id):
        from database import update_statut_commande
        if not commande_id:
            return "⚠️ Entre l'ID !"
        update_statut_commande(int(commande_id), "prête")
        return f"✅ Commande #{int(commande_id)} marquée prête !"

    def marquer_servi(commande_id):
        from database import update_statut_commande
        if not commande_id:
            return "⚠️ Entre l'ID !"
        update_statut_commande(int(commande_id), "servie")
        return f"✅ Commande #{int(commande_id)} marquée servie !"

    def marquer_paye(commande_id):
        from database import update_statut_commande
        if not commande_id:
            return "⚠️ Entre l'ID !"
        update_statut_commande(int(commande_id), "payée")
        return f"✅ Commande #{int(commande_id)} encaissée !"

    # Connexion
    btn_login.click(
        fn=connexion,
        inputs=[username, password],
        outputs=[msg, login_page, dashboard_gerant, dashboard_cuisinier, dashboard_serveur, dashboard_caissier]
    )

    # Déconnexions
    for btn in [btn_logout_gerant, btn_logout_cuisinier, btn_logout_serveur, btn_logout_caissier]:
        btn.click(
            fn=deconnexion,
            outputs=[login_page, dashboard_gerant, dashboard_cuisinier, dashboard_serveur, dashboard_caissier]
        )

    # Gérant actions
    btn_ajouter_staff.click(fn=ajouter_staff, inputs=[staff_nom, staff_username, staff_password, staff_role], outputs=res_staff)
    btn_voir_staff.click(fn=voir_staff, outputs=staff_liste)
    btn_ajouter_plat.click(fn=ajouter_plat_fn, inputs=[plat_nom, plat_prix, plat_categorie, plat_tags, plat_photo], outputs=[res_plat, plat_nom, plat_prix, plat_categorie, plat_tags, plat_photo])
    btn_voir_commandes.click(fn=voir_commandes_fn, outputs=commandes_gerant)

    # Cuisinier actions
    btn_refresh_cuisinier.click(fn=lambda: voir_commandes_fn("en attente"), outputs=commandes_cuisinier)
    btn_pret.click(fn=marquer_pret, inputs=commande_id_pret, outputs=res_cuisinier)

    # Serveur actions
    btn_refresh_serveur.click(fn=lambda: voir_commandes_fn("prête"), outputs=commandes_serveur)
    btn_servi.click(fn=marquer_servi, inputs=commande_id_servi, outputs=res_serveur)

    # Caissier actions
    btn_refresh_caissier.click(fn=lambda: voir_commandes_fn("servie"), outputs=commandes_caissier)
    btn_paye.click(fn=marquer_paye, inputs=commande_id_paye, outputs=res_caissier)

if __name__ == "__main__":
    app.launch()