from pypdf import PdfReader

reader = PdfReader("data/hg_nrw.pdf")

# 1. Alle Seiten zu einem Text zusammenfügen
seiten_texte = [seite.extract_text() for seite in reader.pages]
text = "\n".join(seiten_texte)

# 2. In Zeilen zerlegen und Fußzeilen weglassen
zeilen = text.split("\n")
saubere_zeilen = []
for zeile in zeilen:
    if zeile.startswith("Herausgeber: Im Namen der Landesregierung,"):
        continue
    if "Friedrichstr. 62-80" in zeile:
        continue
    saubere_zeilen.append(zeile)

print("Zeilen vorher:", len(zeilen))
print("Zeilen nachher:", len(saubere_zeilen))

import re

text = "\n".join(saubere_zeilen)

anzahl = len(re.findall(r"-\n[a-zäöüß]", text))
print("Silbentrennungen gefunden:", anzahl)

text = re.sub(r"-\n([a-zäöüß])", r"\1", text)

print("Erfüllung" in text)

zeilen = text.split("\n")
ohne_fussnoten = []
in_fussnote = False                      # Schalter ist am Anfang aus

for zeile in zeilen:
    if zeile.startswith("Fußnoten"):
        in_fussnote = True                # Schalter an
        continue
    ist_textanfang = (re.match(r"^\(\d", zeile)
                      or zeile.strip() == ""
                      or re.match(r"^§ \d+[a-z]? *$", zeile))
    if in_fussnote and ist_textanfang:
        in_fussnote = False                # Schalter aus
    if in_fussnote:
        continue                              # Zeile überspringen
    ohne_fussnoten.append(zeile)

text = "\n".join(ohne_fussnoten)
print("Zeilen nach Fußnoten-Entfernung:", len(ohne_fussnoten))
print("Fußnoten" in text)
with open("data/hg_bereinigt.txt", "w", encoding="utf-8") as f:
    f.write(text)