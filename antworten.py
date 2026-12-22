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

def antworte(frage):
    treffer = suche(frage, k=3)
    kontext = "\n\n".join(c["text"] for c in treffer)

    prompt = f"""Du bist ein Assistent für das Hochschulgesetz NRW.
1. Beginne mit einer direkten Antwort in einem Satz.
   NUR wenn die Frage mit Ja oder Nein beantwortet werden kann,
   beginne mit "Ja" oder "Nein". Bei Fragen mit Wie, Was, Wann, Wer
   beginne direkt mit der Antwort.
2. Nenne danach die Quelle als "§ X Abs. Y".
3. Wenn KEINE Quelle zur Frage passt, antworte NUR mit dem Satz
   "Dazu steht nichts im Hochschulgesetz." und sonst nichts.
4. Antworte auf Deutsch in höchstens 4 Sätzen.

AUSZUG:
{kontext}

FRAGE: {frage}

ANTWORT:"""

    antwort = ollama.chat(
        model="qwen2.5:7b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return antwort["message"]["content"]


if __name__ == "__main__":
    frage = input("Deine Frage zum Hochschulgesetz NRW: ")
    print(antworte(frage))