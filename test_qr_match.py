import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from src.notifier.telegram import Notifier
from src.browser.zhanfu import ZhanfuBrowser
from src.duoke_reply.duoke import DuokeReply

# Dummy browser and notifier for testing
class DummyBrowser:
    def ensure_focused(self, title): return True
class DummyNotifier:
    def notify_unmatched_sync(self, *a, **kw): print(f"  [NOTIFY] unmatched: {a[1][:40]}")
    def send_sync(self, m): pass

config = {"duoke": {"min_confidence": 0.15, "work_hours_start": "00:00", "work_hours_end": "23:59"}}
bot = DuokeReply(DummyBrowser(), DummyNotifier(), config)

tests = [
    "halo kak, ada stock ga?",
    "ongkir ke jakarta berapa kak?",
    "barangnya rusak nih bro",
    "berapa harga produk ini?",
    "kapan dikirim kak?",
    "terima kasih banyak ya",
    "bisa video call ga?",
    "apakah ini asli samsung?",
    "bisa COD kak?",
    "pengiriman berapa hari kak?",
    "saya mau refund kak",
    "baterai cepat habis",
]

print("=== Two-step group match ===\n")
for msg in tests:
    result = bot._match_quick_reply(msg)
    if result:
        print(f"  OK  '{msg}' -> {result}")
    else:
        print(f"  --  '{msg}' -> (no match)")
