import gradio as gr
from chatbot import chatte

def nur_text(inhalt):
    # Gradio speichert Nachrichten manchmal als Liste von Bausteinen statt als reinen Text
    if isinstance(inhalt, list):
        return " ".join(b.get("text", "") for b in inhalt if isinstance(b, dict))
    return inhalt

def antworte_im_browser(nachricht, history):
    verlauf = [{"role": m["role"], "content": nur_text(m["content"])} for m in history]
    return chatte(nachricht, verlauf)

gr.ChatInterface(
    fn=antworte_im_browser,
    title="Chatbot zum Hochschulgesetz NRW",
    examples=["Kann ich eine Prüfung wiederholen?", "Was ist ein Teilzeitstudium?"],
).launch()