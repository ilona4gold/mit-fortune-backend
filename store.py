from datetime import datetime, timezone
import os

COOLDOWN_HOURS = int(os.getenv('COOLDOWN_HOURS', '19'))

class MemStore:
    def __init__(self):
        self.users = {}

    def now(self):
        return datetime.now(timezone.utc)

    def get(self, uid: int):
        return self.users.get(uid, {"last_play_at": None, "attempt": 0, "pair_index": None})

    def set(self, uid: int, data: dict):
        self.users[uid] = data

    def can_play(self, uid: int):
        info = self.get(uid)
        last = info.get('last_play_at')
        if not last:
            return True, 0
        delta = self.now() - last
        remain = COOLDOWN_HOURS*3600 - delta.total_seconds()
        return (remain <= 0), max(0, int(remain))

    def start_session(self, uid: int):
        info = self.get(uid)
        info['attempt'] = 0
        info['pair_index'] = None
        self.set(uid, info)
        return info

    def end_session(self, uid: int):
        info = self.get(uid)
        info['last_play_at'] = self.now()
        info['attempt'] = 0
        info['pair_index'] = None
        self.set(uid, info)

STORE = MemStore()