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

with open("data/testfragen.json", encoding="utf-8") as f:
    testfragen = json.load(f)

# nur Fragen, deren Antwort im Gesetz steht
testfragen = [t for t in testfragen if len(t["erwartet"]) > 0]

for k in [1, 3, 5]:
    treffer_anzahl = 0
    for t in testfragen:
        ergebnisse = suche(t["frage"], k)
        gefundene_paragraphen = [c["paragraph"] for c in ergebnisse]
        if any(p in gefundene_paragraphen for p in t["erwartet"]):
            treffer_anzahl += 1
        else:
            print(f"  k={k} verfehlt: {t['frage']}  (gefunden: {gefundene_paragraphen})")
    print(f"Hit Rate @ {k}: {treffer_anzahl} / {len(testfragen)} = {treffer_anzahl / len(testfragen):.0%}")