import json
import os

DEFAULT_SETTINGS = {
    "player_name": "Player",
    "character": "default",  # идентификатор персонажа (пока просто строка)
    "world_width": 100,      # ширина мира в тайлах
    "world_height": 30       # высота мира в тайлах
}

SETTINGS_FILE = "settings.json"

def load_settings():
    """Загружает настройки из файла, если он существует."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                # Убедимся, что все ключи есть
                for key, value in DEFAULT_SETTINGS.items():
                    if key not in settings:
                        settings[key] = value
                return settings
        except:
            pass
    return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    """Сохраняет настройки в JSON-файл."""
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=4, ensure_ascii=False)

# Глобальный объект настроек
current_settings = load_settings()