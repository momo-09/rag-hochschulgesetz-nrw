from fastapi import FastAPI
from pydantic import BaseModel
from antworten import antworte

app = FastAPI()

class Anfrage(BaseModel):
    frage: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/frage")
def frage_stellen(anfrage: Anfrage):
    antwort = antworte(anfrage.frage)
    return {"frage": anfrage.frage, "antwort": antwort}