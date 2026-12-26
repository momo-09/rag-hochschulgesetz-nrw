import ollama

verlauf = [{"role": "system", "content": "Antworte immer nur auf Deutsch."}]

while True:
    frage = input("Du: ")
    if frage == "exit":
        break

    verlauf.append({"role": "user", "content": frage})
    antwort = ollama.chat(model="qwen2.5:7b", messages=verlauf, options={"temperature": 0})
    text = antwort["message"]["content"]
    verlauf.append({"role": "assistant", "content": text})

    print("Bot:", text)