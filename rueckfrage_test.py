import ollama
from antworten import suche

def umformulieren(verlauf, frage):
    if len(verlauf) == 0:
        return frage
    gespraech = "\n".join(f'{m["role"]}: {m["content"]}' for m in verlauf)
    prompt = f"""Hier ist ein Gespräch:
{gespraech}

Formuliere die letzte Frage so um, dass sie ohne das Gespräch verständlich ist.
Gib NUR die umformulierte Frage zurück, sonst nichts.

Letzte Frage: {frage}"""
    antwort = ollama.chat(model="qwen2.5:7b",
                          messages=[{"role": "user", "content": prompt}],
                          options={"temperature": 0})
    return antwort["message"]["content"]

verlauf = [
    {"role": "user", "content": "Kann ich eine Prüfung wiederholen?"},
    {"role": "assistant", "content": "Ja, das regelt die Prüfungsordnung (§ 64 Abs. 2)."},
]
neu = umformulieren(verlauf, "Und wie oft?")
print("UMFORMULIERT:", neu)
for c in suche(neu, k=3):
    print("  ", c["text"][:70])