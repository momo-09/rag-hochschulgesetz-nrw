import ollama
from antworten import suche

REGELN = """Du bist ein Assistent für das Hochschulgesetz NRW. Antworte immer auf Deutsch.
1. Beginne mit einer direkten Antwort in einem Satz.
   NUR wenn die Frage mit Ja oder Nein beantwortet werden kann,
   beginne mit "Ja" oder "Nein". Bei Fragen mit Wie, Was, Wann, Wer
   beginne direkt mit der Antwort.
2. Nenne danach die Quelle als "§ X Abs. Y".
3. Wenn KEINE Quelle zur Frage passt, antworte NUR mit dem Satz
   "Dazu steht nichts im Hochschulgesetz." und sonst nichts.
4. Antworte auf Deutsch in höchstens 4 Sätzen."""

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

def chatte(frage, verlauf):
    suchfrage = umformulieren(verlauf, frage)
    treffer = suche(suchfrage, k=3)
    kontext = "\n\n".join(c["text"] for c in treffer)

    aktuell = {"role": "user", "content": f"AUSZUG:\n{kontext}\n\nFRAGE: {frage}"}
    nachrichten = [{"role": "system", "content": REGELN}] + verlauf + [aktuell]

    antwort = ollama.chat(model="qwen2.5:7b", messages=nachrichten, options={"temperature": 0})
    return antwort["message"]["content"]


if __name__ == "__main__":
    verlauf = []
    while True:
        frage = input("Du: ")
        if frage == "exit":
            break
        text = chatte(frage, verlauf)
        verlauf.append({"role": "user", "content": frage})
        verlauf.append({"role": "assistant", "content": text})
        print("Bot:", text)