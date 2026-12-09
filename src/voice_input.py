import json
import queue
from pathlib import Path
import sounddevice as sd
from vosk import Model, KaldiRecognizer
from brain import AirisBrain

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "vosk-model-small-es-0.42"
SAMPLE_RATE = 16000


class AirisListener:
    def __init__(self, model_path: Path = MODEL_PATH):
        if not model_path.exists():
            raise FileNotFoundError(f"No se encontró el modelo de Vosk en: {model_path}")

        print("[INFO] Cargando modelo de voz offline...")
        self.model = Model(str(model_path))
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)
        self.audio_queue = queue.Queue()

    def _audio_callback(self, indata, frames, time, status):
        """Callback que recibe bloques de audio del micrófono en segundo plano."""
        if status:
            print(f"[AVISO Audio]: {status}")
        self.audio_queue.put(bytes(indata))

    def listen_and_respond(self, brain: AirisBrain):
        """Escucha continuamente el micrófono y envía frases completas al cerebro IA."""
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=self._audio_callback,
        ):
            print("\n=== Airis está escuchando (di 'salir' o presiona Ctrl+C para terminar) ===")
            while True:
                data = self.audio_queue.get()
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").strip()

                    if not text:
                        continue

                    print(f"\nTú (voz): {text}")

                    if text.lower() in {"salir", "cerrar", "adiós", "adios"}:
                        brain.player.stop()
                        print("Airis: Hasta luego.")
                        break

                    respuesta = brain.think_and_act(text)
                    print(f"Airis: {respuesta}")


if __name__ == "__main__":
    airis_brain = AirisBrain()
    listener = AirisListener()
    try:
        listener.listen_and_respond(airis_brain)
    except KeyboardInterrupt:
        airis_brain.player.stop()
        print("\n[INFO] Sesión de voz finalizada.")