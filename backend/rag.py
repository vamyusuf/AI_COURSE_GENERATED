import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFaceEndpoint
from langchain.chains import RetrievalQA

# Charger les variables d'environnement (.env)
load_dotenv()

# Configuration
DB_DIR = "chroma_db"
LLM_REPO_ID = "mistralai/Mistral-7B-Instruct-v0.3" # Modèle performant

def load_rag_chain():
    print(" Chargement du système RAG...")

    # 1. Vérifier la clé API
    if not os.getenv("HUGGINGFACEHUB_API_TOKEN"):
        raise ValueError(" Clé API manquante ! Vérifiez votre fichier .env")

    # 2. Charger la base vectorielle existante
    if not os.path.exists(DB_DIR):
        raise FileNotFoundError(f" Le dossier '{DB_DIR}' n'existe pas. Lancez d'abord ingestion.py.")

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)

    # 3. Configurer le LLM (Le Cerveau)
    llm = HuggingFaceEndpoint(
        repo_id=LLM_REPO_ID,
        task="text-generation",
        max_new_tokens=512,
        do_sample=False, # False = plus déterministe (meilleur pour les cours)
        temperature=0.1, # Température basse = moins d'hallucinations
    )

    # 4. Créer la chaîne de questions-réponses
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff", # "Stuff" = on met tout le contexte dans le prompt
        retriever=vector_db.as_retriever(search_kwargs={"k": 3}), # On récupère les 3 meilleurs passages
        return_source_documents=True # Important pour citer les sources
    )

    print(" Système RAG prêt !")
    return qa_chain

# --- ZONE DE TEST ---
if __name__ == "__main__":
    try:
        chain = load_rag_chain()
        
        print("\n Posez une question sur votre cours (ou 'q' pour quitter)")
        while True:
            query = input("\n Question : ")
            if query.lower() in ['q', 'quit']:
                break
            
            print(" Réflexion en cours...")
            response = chain.invoke({"query": query})
            
            print(f"\n Réponse :\n{response['result']}")
            print("\n Sources :")
            for doc in response['source_documents']:
                print(f"   - Page {doc.metadata.get('page', '?')}")
                
    except Exception as e:
        print(f"\n Erreur : {e}")