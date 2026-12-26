import os
import json
import threading

# Хранилище на JSON-файлах (работает без внешней базы данных).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('DATA_DIR') or BASE_DIR

USERS_FILE = 'user_data.json'
CLANS_FILE = 'clans_data.json'
PROMOS_FILE = 'promo_data.json'
NFTS_FILE = 'nft_data.json'
MARKET_FILE = 'market_data.json'

_lock = threading.RLock()


def _file_path(filename):
    return os.path.join(DATA_DIR, filename)


def _read_json(filename):
    path = _file_path(filename)
    with _lock:
        if not os.path.exists(path):
            return {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f"[DB] Ошибка чтения {filename}: {e}")
            return {}
    return data if isinstance(data, dict) else {}


def _serialize(data):
    # Данные могут меняться из другого потока прямо во время сериализации —
    # в этом случае просто пробуем ещё раз.
    for attempt in range(3):
        try:
            return json.dumps(data, ensure_ascii=False, indent=2)
        except RuntimeError:
            if attempt == 2:
                raise


def _write_json(filename, data):
    path = _file_path(filename)
    tmp_path = path + '.tmp'
    payload = _serialize(data)
    with _lock:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(tmp_path, 'w', encoding='utf-8') as f:
            f.write(payload)
        os.replace(tmp_path, path)


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    for filename in (USERS_FILE, CLANS_FILE, PROMOS_FILE, NFTS_FILE, MARKET_FILE):
        if not os.path.exists(_file_path(filename)):
            _write_json(filename, {})


init_db()


def _load_dict(filename, key_type=str):
    result = {}
    for key, value in _read_json(filename).items():
        try:
            result[key_type(key)] = value
        except (TypeError, ValueError):
            print(f"[DB] Пропущен некорректный ключ {key!r} в {filename}")
    return result


def load_all_users():
    return _load_dict(USERS_FILE, int)


def save_user(user_id, data):
    users = _read_json(USERS_FILE)
    users[str(int(user_id))] = data
    _write_json(USERS_FILE, users)


def save_all_users(user_balances):
    _write_json(USERS_FILE, user_balances)


def load_all_clans():
    return _load_dict(CLANS_FILE, str)


def save_all_clans(clans):
    _write_json(CLANS_FILE, clans)


def load_all_promos():
    return _load_dict(PROMOS_FILE, str)


def save_all_promos(promos):
    _write_json(PROMOS_FILE, promos)


def load_all_nfts():
    return _load_dict(NFTS_FILE, int)


def save_all_nfts(nfts):
    _write_json(NFTS_FILE, nfts)


def load_all_market():
    return _load_dict(MARKET_FILE, int)


def save_all_market(market):
    _write_json(MARKET_FILE, market)
