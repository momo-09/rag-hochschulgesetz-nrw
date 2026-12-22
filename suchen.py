import json
import numpy as np
import ollama

with open("data/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)
vektoren = np.load("data/vektoren.npy")

def kosinus(a, b):
    return (np.dot(a,b))/(np.linalg.norm(a)*np.linalg.norm(b))          # deine Funktion von vorhin

frage = "Wie oft darf ich eine Prüfung wiederholen?"
frage_vektor = np.array(ollama.embed(model="bge-m3", input=frage)["embeddings"][0])

aehnlichkeiten = []
for v in vektoren:
    aehnlichkeiten.append(kosinus(frage_vektor, v))

beste = np.argsort(aehnlichkeiten)[::-1][:3]

for i in beste:
    print(f"{aehnlichkeiten[i]:.3f}  {chunks[i]['paragraph']} {chunks[i]['titel']}")
    print(chunks[i]["text"][:300])
    print("---")