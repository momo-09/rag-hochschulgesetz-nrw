import numpy as np
import ollama

saetze = [
    "Wie oft darf ich durch eine Klausur fallen?",
    "Prüfungsleistungen können zweimal wiederholt werden.",
    "Die Mensa öffnet um 11 Uhr.",
]

antwort = ollama.embed(model="bge-m3", input=saetze)
vektoren = np.array(antwort["embeddings"])
print("Form:", vektoren.shape)

def kosinus(a, b):
    return (np.dot(a,b))/(np.linalg.norm(a)*np.linalg.norm(b))   # deine Formel mit np.dot und np.linalg.norm

print("Frage vs. Gesetz:", kosinus(vektoren[0], vektoren[1]))
print("Frage vs. Mensa: ", kosinus(vektoren[0], vektoren[2]))