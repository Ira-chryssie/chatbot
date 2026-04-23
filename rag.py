import sqlite3
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Modèle pour transformer le texte en vecteurs
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def charger_menu_dans_chroma():
    # Récupérer le menu depuis la base de données
    conn = sqlite3.connect("novahost.db")
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prix, categorie FROM menu WHERE disponible = 1")
    plats = cursor.fetchall()
    conn.close()

    if not plats:
        print("⚠️ Aucun plat dans la base de données !")
        return None

    # Transformer chaque plat en document
    documents = []
    for nom, prix, categorie in plats:
        texte = f"{nom} - {prix} Fbu - Catégorie: {categorie}"
        documents.append(Document(page_content=texte))

    # Stocker dans Chroma
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory="./chroma_db"
    )

    print("✅ Menu chargé dans Chroma !")
    return vectorstore

def get_retriever():
    vectorstore = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )
    return vectorstore.as_retriever()

if __name__ == "__main__":
    charger_menu_dans_chroma()