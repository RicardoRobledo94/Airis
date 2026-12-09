#importar librerias
import sqlite3  
from pathlib import Path
from tinytag import TinyTag

# Rutas base del proyecto (apuntando a Airis/data)
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "airis_library.db"
SAMPLE_MUSIC_DIR = BASE_DIR / "data" / "music"

AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg", ".m4a"}


def init_db():
    """Crea la base de datos SQLite y la tabla 'tracks' si no existen."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist TEXT NOT NULL,
                album TEXT,
                genre TEXT,
                duration REAL,
                file_path TEXT UNIQUE NOT NULL
            )
        """)
        conn.commit()


def scan_and_index(music_folder: Path = SAMPLE_MUSIC_DIR):
    """Escanea una carpeta en busca de audio, lee metadatos y los guarda en SQLite."""
    if not music_folder.exists():
        print(f"[ERROR] La carpeta no existe: {music_folder}")
        return

    added_count = 0
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        for file in music_folder.rglob("*"):
            if file.suffix.lower() in AUDIO_EXTENSIONS:
                try:
                    tag = TinyTag.get(file)
                    title = tag.title or file.stem
                    artist = tag.artist or "Desconocido"
                    album = tag.album or "Sin Álbum"
                    genre = tag.genre or "Sin Género"
                    duration = round(tag.duration or 0.0, 2)

                    cursor.execute("""
                        INSERT OR IGNORE INTO tracks (title, artist, album, genre, duration, file_path)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (title, artist, album, genre, duration, str(file)))

                    if cursor.rowcount > 0:
                        added_count += 1
                except Exception as e:
                    print(f"[AVISO] No se pudo leer {file.name}: {e}")

        conn.commit()
    print(f"[OK] Escaneo completado. Canciones nuevas indexadas: {added_count}")


def list_all_tracks():
    """Devuelve todas las canciones registradas en la base de datos."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, artist, duration FROM tracks ORDER BY artist, title")
        return cursor.fetchall()


if __name__ == "__main__":
    init_db()
    scan_and_index()
    tracks = list_all_tracks()
    print(f"\n--- Librería actual de Airis ({len(tracks)} pistas) ---")
    for t in tracks:
        print(f"[{t[0]}] {t[2]} - {t[1]} ({t[3]}s)")