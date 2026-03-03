import os
from dotenv import load_dotenv # Import pour lire le .env
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEndpoint # Mise à jour import récent
from langchain.chains import RetrievalQA

# 1. Charger les variables d'environnement (la clé API)
load_dotenv()

# Vérification de sécurité
api_key = os.getenv("HUGGINGFACEHUB_API_TOKEN")
if not api_key:
    raise ValueError(" ERREUR : La clé API HuggingFace est introuvable. Vérifiez votre fichier .env")

# Configuration des dossiers
DB_DIR = "chroma_db"

def load_rag_system():
    print(" Chargement du système RAG...")

    # 2. Charger la base de données existante
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    # Vérifie si la base existe
    if not os.path.exists(DB_DIR):
        raise FileNotFoundError(f" Le dossier '{DB_DIR}' n'existe pas. Lancez d'abord ingestion.py.")

    vector_db = Chroma(persist_directory=DB_DIR, embedding_function=embedding_model)
    
    # 3. Configurer le LLM (Mistral-7B via API)
    repo_id = "mistralai/Mistral-7B-Instruct-v0.2"
    
    llm = HuggingFaceEndpoint(
        repo_id=repo_id,
        temperature=0.3, # Créativité modérée
        max_new_tokens=512, # Longueur de réponse max
        huggingfacehub_api_token=api_key # On passe la clé explicitement
    )

    # 4. Créer la chaîne de récupération
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vector_db.as_retriever(search_kwargs={"k": 3}),
        return_source_documents=True
    )
    
    print(" Système RAG prêt à l'emploi !")
    return qa_chain

# --- Zone de Test ---
if __name__ == "__main__":
    try:
        qa = load_rag_system()
        print("\n Le système est prêt. Posez une question sur vos documents.")
        
        while True:
            question = input("\n Votre question (ou 'q' pour quitter) : ")
            if question.lower() in ['q', 'quit', 'exit']:
                break
            
            print(" Génération de la réponse...")
            result = qa.invoke({"query": question})
            
            print(f"\n RÉPONSE :\n{result['result']}")
            print("\n SOURCES :")
            for doc in result['source_documents']:
                # Affiche le nom du fichier et la page (si dispo)
                source_name = os.path.basename(doc.metadata.get('source', 'Inconnu'))
                page_num = doc.metadata.get('page', 0) + 1
                print(f"   - {source_name} (Page {page_num})")
                
    except Exception as e:
        print(f"\n Une erreur est survenue : {e}")