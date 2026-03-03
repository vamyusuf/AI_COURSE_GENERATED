import { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { BookOpen, Upload, Loader2, FileText, CheckCircle, AlertCircle } from 'lucide-react';

function App() {
  const[topic, setTopic] = useState("");
  const [level, setLevel] = useState("Intermédiaire");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [course, setCourse] = useState(null);
  const [status, setStatus] = useState("");

  // Étape 1 : Uploader le PDF
  const handleUpload = async () => {
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);

    try {
      setStatus(" Envoi du document en cours...");
      // Appel au Backend FastAPI
      await axios.post("http://localhost:8000/upload-document/", formData);
      setStatus(" Document analysé et mémorisé avec succès !");
    } catch (error) {
      console.error(error);
      setStatus(" Erreur lors de l'envoi. Vérifiez que le backend tourne.");
    }
  };

  // Étape 2 : Générer le cours
  const handleGenerate = async () => {
    if (!topic) {
      alert("Veuillez entrer un sujet.");
      return;
    }
    
    setLoading(true);
    setCourse(null);
    setStatus("🤖 L'Agent IA planifie et rédige votre cours. Veuillez patienter...");

    try {
      const response = await axios.post("http://localhost:8000/generate-course/", {
        topic: topic,
        level: level
      });
      setCourse(response.data.markdown_content);
      setStatus(""); // On efface le statut car c'est un succès
    } catch (error) {
      console.error(error);
      setStatus(" Erreur lors de la génération du cours.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen p-8 max-w-6xl mx-auto font-sans">
      {/* En-tête de la page */}
      <header className="mb-10 text-center">
        <h1 className="text-4xl font-bold text-indigo-900 flex justify-center items-center gap-3">
          <BookOpen className="w-10 h-10" />
          Système Intelligent de Génération de Cours
        </h1>
        <p className="text-gray-600 mt-3 text-lg">Projet de Fin d'Études - Éducation Augmentée par l'IA</p>
      </header>

      <div className="grid md:grid-cols-12 gap-8">
        
        {/* COLONNE GAUCHE : Paramètres (4 colonnes sur 12) */}
        <div className="md:col-span-4 space-y-6">
          
          {/* Bloc 1 : Upload de document */}
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-800">
              <Upload className="w-5 h-5 text-indigo-600" /> 1. Source Documentaire
            </h2>
            <input 
              type="file" 
              accept=".pdf"
              onChange={(e) => setFile(e.target.files[0])}
              className="block w-full text-sm text-gray-500 mb-3 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100"
            />
            <button 
              onClick={handleUpload}
              disabled={!file}
              className="w-full bg-gray-800 text-white py-2 rounded-lg hover:bg-gray-700 transition disabled:opacity-50 font-medium"
            >
              Analyser le PDF
            </button>
          </div>

          {/* Bloc 2 : Configuration du cours */}
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 text-gray-800">
              <FileText className="w-5 h-5 text-indigo-600" /> 2. Configuration Pédagogique
            </h2>
            
            <label className="block text-sm font-medium text-gray-700 mb-1">Sujet du cours</label>
            <input 
              type="text" 
              placeholder="Ex: Les réseaux de neurones..."
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="w-full p-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none mb-4"
            />

            <label className="block text-sm font-medium text-gray-700 mb-1">Niveau cognitif</label>
            <select 
              value={level}
              onChange={(e) => setLevel(e.target.value)}
              className="w-full p-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none mb-6 bg-white"
            >
              <option>Débutant</option>
              <option>Intermédiaire</option>
              <option>Avancé</option>
            </select>

            <button 
              onClick={handleGenerate}
              disabled={loading}
              className="w-full bg-indigo-600 text-white py-3 rounded-lg font-bold hover:bg-indigo-700 transition shadow-lg shadow-indigo-200 flex justify-center items-center gap-2 disabled:opacity-60"
            >
              {loading ? <><Loader2 className="animate-spin" /> Génération...</> : " Générer le Cours"}
            </button>
          </div>

          {/* Affichage des messages de statut */}
          {status && (
            <div className={`p-4 rounded-lg flex items-start gap-3 ${status.includes('❌') ? 'bg-red-50 text-red-700 border border-red-200' : 'bg-blue-50 text-blue-700 border border-blue-200'}`}>
              {status.includes('❌') ? <AlertCircle className="w-5 h-5 shrink-0" /> : <CheckCircle className="w-5 h-5 shrink-0" />}
              <p className="text-sm font-medium">{status}</p>
            </div>
          )}

        </div>

        {/* COLONNE DROITE : Affichage du cours (8 colonnes sur 12) */}
        <div className="md:col-span-8 bg-white p-8 rounded-xl shadow-md border border-gray-200 min-h-[600px]">
          {course ? (
            <div className="prose prose-indigo max-w-none">
              <div className="flex justify-between items-center mb-6 pb-4 border-b border-gray-100">
                <span className="text-green-600 font-semibold flex items-center gap-2 bg-green-50 px-3 py-1 rounded-full text-sm border border-green-200">
                  <CheckCircle className="w-4 h-4" /> Cours prêt
                </span>
                {/* Bouton d'export PDF factice pour l'instant (Slide 10) */}
                <button className="text-sm text-gray-500 hover:text-indigo-600 font-medium">
                   Exporter en PDF
                </button>
              </div>
              
              {/* C'est ici que la magie de l'IA s'affiche */}
              <ReactMarkdown>{course}</ReactMarkdown>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-gray-400 text-center">
              <BookOpen className="w-20 h-20 mb-4 opacity-20 text-indigo-900" />
              <h3 className="text-xl font-medium text-gray-500 mb-2">Aucun cours généré</h3>
              <p className="max-w-sm">Importez un document à gauche, définissez vos paramètres et laissez l'Agent IA construire votre cours sur mesure.</p>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}

export default App;