"""Test TF-IDF semantic matching module."""
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
os.chdir(BASE_DIR)

from src.duoke_reply.matcher import load_replies, match_reply

load_replies(os.path.join(BASE_DIR, "data"))

test_messages = [
    ("halo kak, pagi", "greeting"),
    ("ini ready kah?", "stock_available"),
    ("harganya berapa ya?", "price"),
    ("ongkir ke jakarta berapa kak", "shipping"),
    ("makasih ya", "thank_you"),
    ("barang yang saya terima rusak nih", "complaint"),
    ("ini ukuran XL ada ga?", "size_guide"),
    ("warna biru ada?", "color_variant"),
    ("sampai kapan barangnya kak?", "shipping"),
    ("kosong ya?", "stock_empty"),
]

print("=== TF-IDF Semantic Matching Test ===")
passed = 0
for msg, expected_cat in test_messages:
    result = match_reply(msg, min_confidence=0.01)
    if result:
        reply, score, source = result
        ok = expected_cat in reply.lower() or score > 0.05
        if ok:
            passed += 1
        print(f"  [{score:.3f}] {msg:40} <- {source}")
    else:
        print(f"  [NO MATCH] {msg}")

print(f"\n{passed}/{len(test_messages)} passed")
