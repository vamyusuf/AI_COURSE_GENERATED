import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Configuration des dossiers
DATA_DIR = "data"
DB_DIR = "chroma_db" # Dossier où la base vectorielle sera sauvegardée

def ingest_documents():
    """
    Lit les PDF, les découpe en morceaux, calcule les embeddings
    et sauvegarde le tout dans ChromaDB.
    """
    print(" Démarrage de l'ingestion des documents...")
    
    # Vérifier si le dossier data existe
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f" Le dossier '{DATA_DIR}' a été créé. Placez-y vos PDF et relancez.")
        return

    # 1. CHARGEMENT DES DOCUMENTS (PDF)
    documents = []
    files = [f for f in os.listdir(DATA_DIR) if f.endswith(".pdf")]
    
    if not files:
        print(f" Aucun fichier PDF trouvé dans '{DATA_DIR}'.")
        return

    for file in files:
        file_path = os.path.join(DATA_DIR, file)
        print(f"    Chargement de : {file}...")
        loader = PyPDFLoader(file_path)
        documents.extend(loader.load())
    
    print(f" {len(documents)} pages chargées.")

    # 2. DÉCOUPAGE EN CHUNKS (Morceaux)
    # On découpe le texte pour qu'il rentre dans le contexte du LLM
    print("  Découpage du texte en chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,    # Taille de chaque morceau (caractères)
        chunk_overlap=200   # Chevauchement pour garder le contexte entre deux morceaux
    )
    chunks = text_splitter.split_documents(documents)
    print(f" Documents découpés en {len(chunks)} morceaux (chunks).")

    # 3. CRÉATION DES EMBEDDINGS ET STOCKAGE (Vector Store)
    print(" Calcul des vecteurs (Embeddings) et sauvegarde dans ChromaDB...")
    
    # On utilise un petit modèle performant et gratuit de HuggingFace
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    # Création et persistance de la base de données
    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=DB_DIR
    )
    
    print(f" Terminé ! La base vectorielle a été créée dans le dossier '{DB_DIR}'.")

if __name__ == "__main__":
    ingest_documents()