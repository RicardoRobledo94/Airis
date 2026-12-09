import json
import ollama
from audio_player import AirisPlayer
from database import list_all_tracks, scan_and_index

SYSTEM_PROMPT = """
Eres Airis, una asistente de inteligencia artificial local y offline diseñada para gestionar música y acompañar al usuario en su computadora.
Tu tono es cercano, directo, ligeramente ingenioso y eficiente. Responde siempre en español de forma breve (1 a 3 oraciones máximo, pensando en que pronto usarás salida de voz).

Cuando el usuario pida acciones musicales, DEBES devolver exclusivamente un objeto JSON válido con esta estructura:
{"action": "play" | "pause" | "resume" | "stop" | "list" | "scan" | "chat", "query": "nombre de cancion o artista si aplica", "reply": "tu respuesta hablada para el usuario"}

Ejemplos:
- Usuario: "Pon algo de neon hearts" -> {"action": "play", "query": "neon hearts", "reply": "Buscando Neon Hearts en tu librería."}
- Usuario: "Pausa la música un momento" -> {"action": "pause", "query": "", "reply": "Música en pausa."}
- Usuario: "¿Qué canciones tengo guardadas?" -> {"action": "list", "query": "", "reply": "Aquí tienes las pistas disponibles en tu biblioteca."}
- Usuario: "¿Cómo estás hoy?" -> {"action": "chat", "query": "", "reply": "Todo operando al cien por ciento en local. ¿Qué escuchamos hoy?"}
"""


class AirisBrain:
    def __init__(self, model: str = "qwen2.5:3b"):
        self.model = model
        self.player = AirisPlayer()
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def think_and_act(self, user_input: str) -> str:
        """Procesa el mensaje con el LLM local, ejecuta la acción y devuelve la respuesta."""
        self.history.append({"role": "user", "content": user_input})

        try:
            response = ollama.chat(
                model=self.model,
                messages=self.history,
                format="json",  # Fuerza salida JSON estructurada
                options={"temperature": 0.3}
            )
            raw_content = response["message"]["content"]
            self.history.append({"role": "assistant", "content": raw_content})

            decision = json.loads(raw_content)
            action = decision.get("action", "chat")
            query = decision.get("query", "")
            reply = decision.get("reply", "Entendido.")

            # Ejecución de acciones en el sistema local
            if action == "play" and query:
                self.player.search_and_play(query)
            elif action == "pause":
                self.player.pause()
            elif action == "resume":
                self.player.resume()
            elif action == "stop":
                self.player.stop()
            elif action == "scan":
                scan_and_index()
            elif action == "list":
                tracks = list_all_tracks()
                print("\n--- Pistas en Airis ---")
                for t in tracks:
                    print(f"[{t[0]}] {t[2]} - {t[1]}")

            return reply

        except Exception as e:
            return f"[Error en núcleo IA]: {e}"


if __name__ == "__main__":
    airis = AirisBrain()
    print("=== Núcleo IA de Airis Iniciado (escribe 'salir' para cerrar) ===")
    while True:
        user_msg = input("\nTú: ").strip()
        if not user_msg:
            continue
        if user_msg.lower() == "salir":
            airis.player.stop()
            print("Airis: Hasta luego.")
            break

        respuesta = airis.think_and_act(user_msg)
        print(f"Airis: {respuesta}")