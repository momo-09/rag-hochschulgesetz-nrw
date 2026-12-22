import json
import numpy as np
import ollama

with open("data/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)
vektoren = np.load("data/vektoren.npy")

def kosinus(a, b):
    return (np.dot(a,b))/(np.linalg.norm(a)*np.linalg.norm(b))  
def suche(frage, k):
    frage_vektor = np.array(ollama.embed(model="bge-m3", input=frage)["embeddings"][0])
    aehnlichkeiten = [kosinus(frage_vektor, v) for v in vektoren]
    beste = np.argsort(aehnlichkeiten)[::-1][:k]
    return [chunks[i] for i in beste]

frage = "Wie oft darf ich eine Prüfung wiederholen?"
treffer = suche(frage, k=3)            # wie viele Treffer? (siehe meine letzte Nachricht)

kontext = "\n\n".join(c["text"] for c in treffer)

prompt = f"""Beantworte die Frage ausschließlich anhand des folgenden Auszugs aus dem Hochschulgesetz NRW.
Nenne die Paragraphen, auf die du dich stützt.
Wenn die Antwort nicht im Auszug steht, sag das ehrlich.

AUSZUG:
{kontext}

FRAGE: {frage}

ANTWORT:"""

antwort = ollama.chat(model="llama3.2:3b", messages=[{"role": "user", "content": prompt}])
print(antwort["message"]["content"])