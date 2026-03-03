# Système Intelligent de Génération de Cours Personnalisés 🎓🤖

**Projet de Fin d’Études - Année Universitaire : 2025/2026**

Ce projet est un tuteur intelligent capable de transformer des bases documentaires passives (PDF/DOCX) en cours structurés et personnalisés en utilisant l'état de l'art de l'Intelligence Artificielle.

## 🌟 Points Clés
- **Ancrage Factuel (RAG)** : Utilisation de la Recherche Augmentée par Récupération pour éliminer les hallucinations.
- **Couche Agentique** : Orchestration par agents IA pour la planification, la rédaction et la vérification pédagogique.
- **Personnalisation Multidimensionnelle** : Adaptation du contenu selon le profil (étudiant/enseignant) et le niveau cognitif (débutant à avancé).

## 🏗️ Architecture Technique
Le système repose sur une convergence technologique moderne :
1. **LLMs** : Mistral-7B / Zephyr-7B pour la fluidité linguistique.
2. **RAG (LangChain & ChromaDB)** : Pour la précision documentaire.
3. **Agents IA** : Pour la structure logique et pédagogique.

## 🛠️ Stack Technologique
- **Frontend** : React.js, Tailwind CSS, Lucide Icons.
- **Backend** : Python, FastAPI, LangChain.
- **NLP & Vecteurs** : HuggingFace Transformers, Sentence-Transformers.
- **Base Vectorielle** : ChromaDB (Local).

## 🚀 Installation et Utilisation

### Prérequis
- Python 3.10+
- Node.js & npm
- Un Token d'API Hugging Face (Gratuit)

### 1. Configuration du Backend
```bash
cd backend
# Création de l'environnement (recommandé : Conda)
conda create -n pfe_ai python=3.11
conda activate pfe_ai
# Installation des dépendances
conda install pytorch torchvision torchaudio cpuonly -c pytorch
pip install -r requirements.txt