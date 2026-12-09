import sqlite3
from pathlib import Path
from rapidfuzz import process, fuzz
import pygame

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "airis_library.db"


class AirisPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.current_track = None
        self.is_paused = False

    def _get_library(self):
        """Obtiene todas las canciones indexadas en SQLite."""
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title, artist, file_path FROM tracks")
            return cursor.fetchall()

    def search_and_play(self, query: str, min_score: int = 55):
        """Busca la mejor coincidencia por título o artista y la reproduce."""
        tracks = self._get_library()
        if not tracks:
            print("[AVISO] La librería está vacía. Ejecuta src/database.py primero.")
            return

        # Creamos un diccionario {id: "Artista - Título"} para búsqueda difusa
        choices = {t[0]: f"{t[2]} - {t[1]}" for t in tracks}
        best_match = process.extractOne(
            query, choices, scorer=fuzz.WRatio, score_cutoff=min_score
        )

        if not best_match:
            print(f"[AIRIS] No encontré ninguna canción parecida a '{query}'.")
            return

        matched_text, score, track_id = best_match
        track = next(t for t in tracks if t[0] == track_id)

        pygame.mixer.music.load(track[3])
        pygame.mixer.music.play()
        self.current_track = track
        self.is_paused = False
        print(f"[REPRODUCIENDO] {track[2]} - {track[1]} (Coincidencia: {round(score)}%)")

    def pause(self):
        if pygame.mixer.music.get_busy() and not self.is_paused:
            pygame.mixer.music.pause()
            self.is_paused = True
            print("[PAUSA] Música pausada.")

    def resume(self):
        if self.is_paused:
            pygame.mixer.music.unpause()
            self.is_paused = False
            print("[REANUDADO] Continuando reproducción.")

    def stop(self):
        pygame.mixer.music.stop()
        self.is_paused = False
        print("[DETENIDO] Reproducción detenida.")


if __name__ == "__main__":
    player = AirisPlayer()
    print("--- Consola de prueba de Airis (escribe 'salir' para terminar) ---")
    while True:
        cmd = input("\nComando (buscar <cancion> | pausa | seguir | parar | salir): ").strip()
        if cmd.lower() == "salir":
            player.stop()
            break
        elif cmd.lower() == "pausa":
            player.pause()
        elif cmd.lower() == "seguir":
            player.resume()
        elif cmd.lower() == "parar":
            player.stop()
        elif cmd.lower().startswith("buscar "):
            query = cmd[7:].strip()
            player.search_and_play(query)
        else:
            player.search_and_play(cmd)