import sqlite3
import gradio as gr
import shutil
import os
from rag import charger_menu_dans_chroma

# Dossier pour stocker les photos
os.makedirs("photos", exist_ok=True)

MOT_DE_PASSE_ADMIN = "novahost2024"

def verifier_mdp(mdp):
    if mdp == MOT_DE_PASSE_ADMIN:
        return gr.update(visible=False), gr.update(visible=True)
    return gr.update(visible=True), gr.update(visible=False)

def ajouter_plat(nom, prix, categorie, tags, photo):
    if not nom or not prix or not categorie:
        return "⚠️ Remplis tous les champs obligatoires !", nom, prix, categorie, None, None

    # Sauvegarder la photo si elle existe
    photo_path = None
    if photo:
        photo_path = f"photos/{nom.replace(' ', '_')}.jpg"
        shutil.copy(photo, photo_path)

    # Convertir les tags en texte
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

    return f"✅ '{nom}' ajouté ! Ajoute un autre plat 😊", "", None, None, None, None

def voir_menu():
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, nom, prix, categorie, tags, disponible FROM menu")
    plats = cursor.fetchall()
    conn.close()

    if not plats:
        return "⚠️ Aucun plat dans le menu !"

    resultat = "🍽️ **Menu actuel :**\n\n"
    for id, nom, prix, categorie, tags, disponible in plats:
        statut = "✅" if disponible else "🔴"
        resultat += f"{statut} **[{id}]** {nom} | {prix} Fbu | {categorie}"
        if tags:
            resultat += f" | 🏷️ {tags}"
        resultat += "\n"
    return resultat

def supprimer_plat(id_plat):
    if not id_plat:
        return "⚠️ Entre l'ID du plat !"
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM menu WHERE id = ?", (int(id_plat),))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return f"🗑️ Plat ID {id_plat} supprimé !"

def desactiver_plat(id_plat):
    if not id_plat:
        return "⚠️ Entre l'ID du plat !"
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE menu SET disponible = 0 WHERE id = ?", (int(id_plat),))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return f"🔴 Plat ID {id_plat} désactivé !"

def activer_plat(id_plat):
    if not id_plat:
        return "⚠️ Entre l'ID du plat !"
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE menu SET disponible = 1 WHERE id = ?", (int(id_plat),))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return f"✅ Plat ID {id_plat} activé !"

def modifier_plat(id_plat, nouveau_nom, nouveau_prix):
    if not id_plat:
        return "⚠️ Entre l'ID du plat !"
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    if nouveau_nom:
        cursor.execute("UPDATE menu SET nom = ? WHERE id = ?", (nouveau_nom, int(id_plat)))
    if nouveau_prix:
        cursor.execute("UPDATE menu SET prix = ? WHERE id = ?", (float(nouveau_prix), int(id_plat)))
    conn.commit()
    conn.close()
    charger_menu_dans_chroma()
    return f"✏️ Plat ID {id_plat} modifié !"

def voir_commandes():
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, client_nom, plats, total, statut, date FROM commandes ORDER BY date DESC")
    commandes = cursor.fetchall()
    conn.close()

    if not commandes:
        return "⚠️ Aucune commande pour l'instant !"

    resultat = "📋 **Commandes :**\n\n"
    for id, client, plats, total, statut, date in commandes:
        resultat += f"🔔 **Commande #{id}**\n"
        resultat += f"👤 Client : {client}\n"
        resultat += f"🍽️ Plats : {plats}\n"
        resultat += f"💰 Total : {total} Fbu\n"
        resultat += f"📌 Statut : {statut}\n"
        resultat += f"🕐 Date : {date}\n"
        resultat += "---\n"
    return resultat

# Interface Admin
with gr.Blocks(title="NovaHost Admin") as admin:
    gr.Markdown("# 🏨 NovaHost - Page Admin")

    # Login
    with gr.Column(visible=True) as login_section:
        gr.Markdown("## 🔐 Connexion Admin")
        mdp_input = gr.Textbox(label="Mot de passe", type="password")
        btn_login = gr.Button("Se connecter", variant="primary")
        login_msg = gr.Textbox(label="")

    # Dashboard Admin
    with gr.Column(visible=False) as dashboard:

        with gr.Tabs():

            # Tab 1 - Ajouter un plat
            with gr.Tab("➕ Ajouter un plat"):
                with gr.Row():
                    nom = gr.Textbox(label="Nom du plat *", placeholder="Ex: Riz au poulet")
                    prix = gr.Number(label="Prix (Fbu) *", value=500, step=500)
                with gr.Row():
                    categorie = gr.Dropdown(
                        choices=["Plats", "Boissons", "Desserts", "Accompagnements"],
                        label="Catégorie *"
                    )
                    tags = gr.CheckboxGroup(
                        choices=["⭐ Recommandé", "🌶️ Épicé", "🥗 Végétarien", "🔥 Populaire", "🆕 Nouveau"],
                        label="Tags"
                    )
                photo = gr.Image(label="📸 Photo du plat (optionnelle)", type="filepath")
                btn_ajouter = gr.Button("➕ Ajouter le plat", variant="primary")
                resultat_ajout = gr.Textbox(label="Résultat")
                btn_ajouter.click(
                    fn=ajouter_plat,
                    inputs=[nom, prix, categorie, tags, photo],
                    outputs=[resultat_ajout, nom, prix, categorie, tags, photo]
                )

            # Tab 2 - Gérer le menu
            with gr.Tab("📋 Gérer le menu"):
                btn_voir = gr.Button("🔄 Actualiser", variant="secondary")
                menu_affiche = gr.Markdown()
                btn_voir.click(fn=voir_menu, outputs=menu_affiche)

                gr.Markdown("---")

                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### ✏️ Modifier un plat")
                        id_modifier = gr.Number(label="ID du plat", step=1)
                        nouveau_nom = gr.Textbox(label="Nouveau nom")
                        nouveau_prix = gr.Number(label="Nouveau prix (Fbu)", step=500)
                        btn_modifier = gr.Button("✏️ Modifier", variant="primary")
                        res_modifier = gr.Textbox(label="Résultat")
                        btn_modifier.click(fn=modifier_plat, inputs=[id_modifier, nouveau_nom, nouveau_prix], outputs=res_modifier)

                    with gr.Column():
                        gr.Markdown("### 🔴 Désactiver / Activer")
                        id_actif = gr.Number(label="ID du plat", step=1)
                        with gr.Row():
                            btn_desactiver = gr.Button("🔴 Désactiver", variant="stop")
                            btn_activer = gr.Button("✅ Activer", variant="primary")
                        res_actif = gr.Textbox(label="Résultat")
                        btn_desactiver.click(fn=desactiver_plat, inputs=id_actif, outputs=res_actif)
                        btn_activer.click(fn=activer_plat, inputs=id_actif, outputs=res_actif)

                    with gr.Column():
                        gr.Markdown("### 🗑️ Supprimer un plat")
                        id_supprimer = gr.Number(label="ID du plat", step=1)
                        btn_supprimer = gr.Button("🗑️ Supprimer", variant="stop")
                        res_supprimer = gr.Textbox(label="Résultat")
                        btn_supprimer.click(fn=supprimer_plat, inputs=id_supprimer, outputs=res_supprimer)

            # Tab 3 - Commandes
            with gr.Tab("🔔 Commandes"):
                btn_commandes = gr.Button("🔄 Actualiser les commandes", variant="secondary")
                commandes_affichees = gr.Markdown()
                btn_commandes.click(fn=voir_commandes, outputs=commandes_affichees)

    btn_login.click(
        fn=verifier_mdp,
        inputs=mdp_input,
        outputs=[login_section, dashboard]
    )

if __name__ == "__main__":
    admin.launch()