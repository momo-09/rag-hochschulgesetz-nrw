# RAG-Assistent für das Hochschulgesetz NRW

Ein lokal laufender Frage-Antwort-Assistent für das **Hochschulgesetz Nordrhein-Westfalen** (Fassung gültig ab 04.08.2026), gebaut mit **Retrieval-Augmented Generation (RAG)**. Studierende können Fragen in Alltagssprache stellen („Reicht ein Attest, wenn ich krank bin?“) und bekommen eine Antwort mit Angabe des Paragraphen.

Der Schwerpunkt des Projekts liegt auf einer **ehrlichen Evaluation**: Suche und Antwortqualität wurden getrennt gemessen, und vier Versionen des Systems wurden systematisch verglichen.

> ⚠️ Kein Ersatz für Rechtsberatung. Antworten können falsch sein. Bitte die genannte Quelle immer selbst prüfen.

## Ergebnisse auf einen Blick

| Version | Modell | Prompt | richtig | teilweise | falsch |
|---|---|---|---|---|---|
| v1 | llama3.2:3b | einfach | 6 | 6 | 11 |
| v2 | llama3.2:3b | feste Regeln | 14 | 4 | 5 |
| v3 | llama3.2:3b | engere Regeln | 13 | 4 | 6 |
| **v3** | **qwen2.5:7b** | **engere Regeln** | **20** | **2** | **1** |

23 Testfragen, davon 2 absichtlich nicht im Gesetz beantwortbar. Die Suche findet den richtigen Paragraphen bei **95 %** der Fragen auf Platz 1 und bei **100 %** unter den Top 3.

## Wie es funktioniert

```
PDF ──► Text bereinigen ──► 693 Chunks (je ein Absatz) ──► Embeddings (bge-m3)
                                                              │
Frage ──► Embedding ──► Kosinus-Ähnlichkeit ──► Top-3-Absätze ─┘
                                                     │
                                  Prompt + Kontext ──► qwen2.5:7b ──► Antwort mit §-Angabe
```

1. **Daten** (`lesen.py`, `bereinigen.py`): Das amtliche PDF (187 Seiten) wird mit `pypdf` gelesen. Entfernt werden Fußzeilen, Silbentrennungen und die Änderungshistorie (Fußnoten).
2. **Chunking** (`chunken.py`): Der Text wird an Paragraphen und dann an Absätzen geteilt. Jeder Chunk bekommt die Überschrift vorangestellt (z. B. „§ 64 Prüfungsordnungen“), damit er auch allein verständlich bleibt. Ergebnis: 693 Chunks, im Median etwa 560 Zeichen.
3. **Embeddings** (`embedding.py`): Jeder Chunk wird mit `bge-m3` (mehrsprachig, 1024 Dimensionen) über Ollama in einen Vektor umgewandelt.
4. **Suche** (`suchen.py`): Die Frage wird eingebettet und per Kosinus-Ähnlichkeit mit allen Chunks verglichen.
5. **Antwort** (`antworten.py`): Die drei ähnlichsten Absätze gehen zusammen mit festen Regeln an das Sprachmodell.

Alles läuft **lokal** mit [Ollama](https://ollama.com), ohne API-Kosten und ohne dass Daten den Rechner verlassen.

## Evaluation

**Testset** (`data/testfragen.json`): 23 Fragen in Studierenden-Sprache, jeweils mit erwartetem Paragraphen und einer am Gesetzestext geprüften Musterantwort. Zwei Fragen (Semesterbeitrag, Vorlesungsbeginn) stehen nicht im Gesetz. Hier ist die richtige Antwort „Dazu steht nichts im Hochschulgesetz“.

**Suche** (`evaluieren_suche.py`): Hit Rate @ k, also der Anteil der Fragen, bei denen der erwartete Paragraph unter den Top-k-Treffern ist.

| k | Hit Rate |
|---|---|
| 1 | 20 / 21 (95 %) |
| 3 | 21 / 21 (100 %) |
| 5 | 21 / 21 (100 %) |

**Antworten** (`evaluieren_antworten.py`, `auswerten.py`): Jede Antwort wurde von Hand mit der Musterantwort verglichen und als *richtig*, *teilweise* oder *falsch* bewertet. Eine erfundene Antwort gilt immer als falsch. Temperature 0, damit die Läufe reproduzierbar sind.

### Was ich dabei gelernt habe

- **Suche und Generation getrennt messen.** Die Suche lag schon früh bei 100 %, die Antworten aber nur bei 26 % richtig. Erst durch die getrennte Messung war klar, dass das Problem beim Sprachmodell liegt.
- **Kleine Modelle befolgen Regeln zu wörtlich.** Mit der Regel „sag, wenn es nicht drinsteht“ hat llama3.2:3b fast jede Antwort so begonnen. Mit „beginne mit Ja oder Nein“ hat es auch „Wie viele …?“-Fragen mit „Ja“ beantwortet. Jeder Prompt hat etwas repariert und etwas anderes kaputt gemacht.
- **Das Modell war die Grenze.** Mit gleichem Prompt hat der Wechsel auf qwen2.5:7b die falschen Antworten von 6 auf 1 gesenkt, und die Halluzinationen (z. B. „höchstens zweimal wiederholen“) sind verschwunden.
- **Mehr Kontext ist nicht automatisch besser.** Mit k=5 statt k=3 wurde das kleine Modell eher verwirrt.

### Grenzen

- Nur 23 Testfragen und ein einziger Bewerter, der beim Bewerten wusste, welche Version er vor sich hat.
- Die Suche wird auf Paragraph-Ebene gemessen. Ein Treffer im richtigen Paragraphen, aber falschen Absatz, zählt als Treffer.
- Das Modell nennt meist den richtigen Paragraphen, aber oft den falschen Absatz.
- Bei einer Frage (Neueinschreibung nach endgültigem Nichtbestehen) antwortet auch das beste System falsch mit „Ja“.
- § 111 geht bei der Bereinigung verloren, weil er keinen nummerierten Absatz hat.
- Von v1 und v2 sind nur die Bewertungen erhalten, nicht die Modellantworten.
- Der Chatbot-Modus wurde nicht mit dem Testset evaluiert, sondern nur von Hand ausprobiert. Mit Gesprächsverlauf lässt das Modell die Quellenangabe manchmal weg.
- Auf einem Intel-Mac ohne GPU braucht qwen2.5:7b etwa 30 bis 40 Sekunden pro Antwort.

## Ausprobieren

Voraussetzung: Python 3 und [Ollama](https://ollama.com).

```bash
ollama pull bge-m3
ollama pull qwen2.5:7b

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python antworten.py
```

### Als Chatbot im Browser

```bash
python app.py
```

Dann `http://127.0.0.1:7860` öffnen. Der Chatbot versteht Rückfragen wie „Und wie oft?“: Vor der Suche formuliert das Sprachmodell die Rückfrage mithilfe des Gesprächsverlaufs zu einer vollständigen Frage um (**Query Rewriting**). Ohne diesen Schritt findet die Suche bei „Und wie oft?“ § 21 („Der Hochschulrat ist mindestens viermal im Jahr …“), mit ihm die richtigen Stellen in § 64. Der Preis ist ein zusätzlicher LLM-Aufruf pro Rückfrage, also mehr Wartezeit.

Den Gesetzesauszug bekommt das Modell nur für die aktuelle Frage. Im Verlauf stehen nur die bisherigen Fragen und Antworten, damit der Kontext nicht mit jeder Frage um drei Paragraphen wächst.

### Als API

```bash
python -m uvicorn api:app --reload
```

Dann `http://127.0.0.1:8000/docs` öffnen und bei `POST /frage` eine Frage stellen. Beispielantwort:

```json
{"frage": "Wer wählt die Rektorin oder den Rektor?", "antwort": "..."}
```

### Mit Docker

Der Container enthält nur die App (Code, Chunks, Vektoren). Ollama mit den Modellen läuft weiter auf dem Rechner selbst, so bleibt das Image klein. Über `host.docker.internal` erreicht der Container das Ollama des Hosts.

```bash
docker build -t rag-hg .
docker run -p 8000:8000 -e OLLAMA_HOST=http://host.docker.internal:11434 rag-hg
```

Die Chunks und Vektoren liegen fertig in `data/`. Um sie neu zu erzeugen: `bereinigen.py` → `chunken.py` → `embedding.py`.

## Projektstruktur

```
data/
  hg_nrw.pdf           Hochschulgesetz NRW, Fassung ab 04.08.2026 (Quelle: recht.nrw.de)
  hg_bereinigt.txt     bereinigter Text
  chunks.json          693 Chunks mit Paragraph und Titel
  vektoren.npy         Embeddings (693 × 1024)
  testfragen.json      Testset
ergebnisse/            Antworten und Bewertungen aller Versionen
lesen.py               erster Test: PDF lesen
bereinigen.py          Fußzeilen, Silbentrennung, Fußnoten entfernen
chunken.py             Text in Absatz-Chunks teilen
embedding_test.py      Experiment: Kosinus-Ähnlichkeit an drei Sätzen
embedding.py           alle Chunks einbetten
suchen.py              semantische Suche
antworten.py           Frage beantworten (RAG)
api.py                 FastAPI: GET /health, POST /frage
chatbot.py             Chat mit Verlauf und Query Rewriting (Terminal)
app.py                 Chat-Oberfläche im Browser (Gradio)
Dockerfile             Container für die API
evaluieren_suche.py    Hit Rate @ k
evaluieren_antworten.py  Antworten für alle Testfragen erzeugen
auswerten.py           Bewertungen zählen
```

## Quelle

Gesetz über die Hochschulen des Landes Nordrhein-Westfalen (Hochschulgesetz – HG), Fassung gültig ab 04.08.2026, [recht.nrw.de](https://recht.nrw.de/lrgv/gesetz/04082026-hochschulgesetz-hg). Gesetzestexte sind amtliche Werke und nach § 5 UrhG gemeinfrei.
