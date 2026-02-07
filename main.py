from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import google.generativeai as genai
import os
from dotenv import load_dotenv

from database import SessionLocal, engine, Base
import models

Base.metadata.create_all(bind=engine)

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()

# ================= DATABASE =================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ProjectCreate(BaseModel):
    name: str
    brand_description: str
    tone: str
    goal: str

@app.get("/projects")
def list_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).all()

@app.post("/projects")
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    new_project = models.Project(**project.dict())
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project

# ================= SIMPLE AI =================

class PostRequest(BaseModel):
    brand: str
    tone: str
    topic: str
    post_type: str

@app.post("/generate")
def generate_post(data: PostRequest):
    prompt = f"""
    Brand: {data.brand}
    Tone: {data.tone}
    Topic: {data.topic}
    Type: {data.post_type}

    Write:
    - 3 Instagram captions
    - 10 hashtags
    - 1 Call To Action
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return {"result": response.text}

# ================= PROJECT-BASED AI =================

class ProjectGenerateRequest(BaseModel):
    topic: str
    post_type: str

@app.post("/generate/{project_id}")
def generate_from_project(
    project_id: int,
    data: ProjectGenerateRequest,
    db: Session = Depends(get_db)
):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()

    if not project:
        return {"error": "Project not found"}

    prompt = f"""
    Brand description: {project.brand_description}
    Tone: {project.tone}
    Business goal: {project.goal}

    Topic: {data.topic}
    Type: {data.post_type}

    Write:
    - 3 Instagram captions
    - 10 hashtags
    - 1 strong Call To Action
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    # AI natijani saqlaymiz
    new_post = models.GeneratedPost(
        project_id=project.id,
        topic=data.topic,
        post_type=data.post_type,
        content=response.text
    )

    db.add(new_post)
    db.commit()

    return {
        "project_id": project.id,
        "project_name": project.name,
        "result": response.text
    }

# ================= HISTORY =================

@app.get("/projects/{project_id}/posts")
def get_project_posts(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.GeneratedPost).filter(
        models.GeneratedPost.project_id == project_id
    ).all()
