import re

with open("data/hg_bereinigt.txt", encoding="utf-8") as f:
    text = f.read()

bloecke = re.split(r"\n(?=§ \d+[a-z]? *\n)", text)
paragraphen = bloecke[1:]
chunks = []

for block in paragraphen:
    zeilen = block.split("\n")
    nummer = zeilen[0].strip()           # z. B. "§ 64"
    titel = zeilen[1].strip()            # z. B. "Prüfungsordnungen"
    rumpf = "\n".join(zeilen[2:])        # alles ab Zeile 2

    absaetze = re.split(r"\n(?=\(\d+[a-z]?\) )", "\n" + rumpf)

    for absatz in absaetze:
        absatz = absatz.strip()
        if absatz == "":
            continue
        chunks.append({
            "paragraph": nummer,
            "titel": titel,
            "text": f"{nummer} {titel}\n{absatz}",
        })

print("Anzahl Chunks:", len(chunks))
print(chunks[0])
import json

with open("data/chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=2)