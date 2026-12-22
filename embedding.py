import json
import numpy as np
import ollama

with open("data/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

texte = [c["text"] for c in chunks]     # welches Feld wollen wir einbetten?

alle_vektoren = []
for start in range(0, len(texte), 32):
    paket = texte[start : start + 32]
    antwort = ollama.embed(model="bge-m3", input=paket)
    alle_vektoren.extend(antwort["embeddings"])
    print(f"{len(alle_vektoren)} / {len(texte)} fertig")

vektoren = np.array(alle_vektoren)
print("Form:", vektoren.shape)
np.save("data/vektoren.npy", vektoren)