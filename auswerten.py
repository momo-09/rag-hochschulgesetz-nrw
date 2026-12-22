import json
from collections import Counter

dateien = {
    "v1 (llama 3b)": "ergebnisse/bewertungen_v1_llama3b.json",
    "v2 (llama 3b)": "ergebnisse/bewertungen_v2_llama3b.json",
    "v3 (llama 3b)": "ergebnisse/v3_llama3b.json",
    "v3 (qwen 7b)":  "ergebnisse/v3_qwen7b.json",
}

for name, pfad in dateien.items():
    with open(pfad, encoding="utf-8") as f:
        ergebnisse = json.load(f)
    zaehler = Counter(e["bewertung"] for e in ergebnisse)
    print(f"{name:15} richtig: {zaehler['richtig']:2}  teilweise: {zaehler['teilweise']:2}  falsch: {zaehler['falsch']:2}")