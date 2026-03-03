import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ingestion import ingest_documents
from course_generator import CourseGenerator

# Autoriser la duplication de DLL (Correction Erreur OMP #15)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class CourseRequest(BaseModel):
    topic: str
    level: str

@app.get("/")
def read_root():
    return {"message": "API du Générateur de Cours IA opérationnelle ! 🚀", "docs": "/docs"}

@app.post("/upload-document/")
async def upload_document(file: UploadFile = File(...)):
    os.makedirs("data", exist_ok=True)
    file_path = os.path.join("data", file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    ingest_documents() # Crée le dossier chroma_db
    return {"status": "success"}

@app.post("/generate-course/")
async def generate_course(request: CourseRequest):
    try:
        generator = CourseGenerator()
        plan = generator.generate_plan(request.topic, request.level)
        
        if not plan:
            raise Exception("L'IA n'a pas pu générer de plan.")

        full_content = f"# {request.topic}\n\n"
        for chapter in plan:
            content = generator.generate_chapter_content(chapter, request.topic, request.level)
            full_content += f"## {chapter}\n\n{content}\n\n"
            
        return {"markdown_content": full_content}
    except Exception as e:
        print(f"❌ ERREUR : {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)