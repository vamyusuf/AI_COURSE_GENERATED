import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from huggingface_hub import InferenceClient

load_dotenv()

class CourseGenerator:
    def __init__(self):
        print("🧠 Initialisation de l'Agent Pédagogique...")

        self.api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
        if not self.api_token:
            raise ValueError("❌ HUGGINGFACEHUB_API_TOKEN manquant dans .env !")

        # ✅ Llama 4 Scout via Groq — modèle confirmé supporté
        self.client = InferenceClient(
            provider="groq",
            api_key=self.api_token,
        )
        self.model = "meta-llama/Llama-4-Scout-17B-16E-Instruct"

        DB_DIR = "chroma_db"
        if os.path.exists(DB_DIR):
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            self.vector_db = Chroma(
                persist_directory=DB_DIR,
                embedding_function=embeddings
            )
            self.retriever = self.vector_db.as_retriever(search_kwargs={"k": 3})
            print("✅ Base de connaissances chargée.")
        else:
            print("⚠️ Aucune base vectorielle trouvée.")
            self.retriever = None

    def _invoke(self, prompt: str) -> str:
        # ✅ Nouvelle syntaxe recommandée par HF pour les providers
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
        )
        return completion.choices[0].message.content

    def generate_plan(self, topic, level):
        print(f"📋 Planification : {topic} ({level})...")
        prompt = (
            f"Tu es un expert pédagogique. "
            f"Sujet : {topic}. Niveau : {level}. "
            f"Génère un plan de cours avec exactement 3 chapitres numérotés "
            f"(1. 2. 3.), un par ligne, sans explication supplémentaire."
        )
        response = self._invoke(prompt)
        plan = [
            line.strip()
            for line in response.split('\n')
            if line.strip() and any(c.isdigit() for c in line[:2])
        ]
        return plan[:3]

    def generate_chapter_content(self, chapter, topic, level):
        print(f"✍️  Rédaction de : {chapter}")
        context = ""
        if self.retriever:
            docs = self.retriever.invoke(f"{topic} {chapter}")
            context = "\n".join([d.page_content for d in docs])

        prompt = (
            f"Rédige le contenu détaillé du chapitre '{chapter}' "
            f"pour un cours sur '{topic}' (Niveau {level}). "
            f"{'Contexte disponible : ' + context if context else ''} "
            f"Sois pédagogue, clair et structuré."
        )
        return self._invoke(prompt)