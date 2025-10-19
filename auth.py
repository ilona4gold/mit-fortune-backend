import hmac, hashlib, urllib.parse, os, json

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

def verify_init_data(init_data: str) -> dict | None:
    if not init_data or not BOT_TOKEN:
        return None
    try:
        data = dict(urllib.parse.parse_qsl(init_data, keep_blank_values=True))
        hash_value = data.pop('hash', None)
        if not hash_value:
            return None
        pairs = [f"{k}={v}" for k,v in sorted(data.items())]
        data_check_string = '\n'.join(pairs)
        secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calc_hash = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc_hash, hash_value):
            return None
        user_raw = data.get('user')
        user = json.loads(user_raw) if user_raw else None
        return user
    except Exception:
        return None