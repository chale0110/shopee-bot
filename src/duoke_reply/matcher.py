"""Semantic matching for quick replies using TF-IDF (no downloads needed)."""
import json
import os
import re
from typing import Optional, Tuple, Dict, List
from collections import Counter
from loguru import logger

_quick_replies: dict = {}
_learned_replies: dict = {}
_vocabulary: set = set()
_idf: dict = {}


def _tokenize(text: str) -> List[str]:
    """Simple tokenizer: lowercase + split on non-alphanumeric."""
    text = text.lower().strip()
    # Split on non-alphanumeric (keep unicode)
    tokens = re.findall(r'\w+', text, re.UNICODE)
    # Remove very short tokens
    return [t for t in tokens if len(t) > 1]


def _compute_idf(docs: List[List[str]]) -> Dict[str, float]:
    """Compute IDF for a set of documents."""
    N = len(docs)
    df = Counter()
    for doc in docs:
        unique = set(doc)
        for token in unique:
            df[token] += 1
    import math
    return {token: math.log((N + 1) / (count + 1)) + 1 for token, count in df.items()}


def _tfidf_vector(tokens: List[str]) -> Dict[str, float]:
    """Convert tokens to TF-IDF vector."""
    tf = Counter(tokens)
    vector = {}
    for token, count in tf.items():
        if token in _idf:
            vector[token] = (count / len(tokens)) * _idf[token]
    return vector


def _cosine_similarity(v1: Dict[str, float], v2: Dict[str, float]) -> float:
    """Compute cosine similarity between two sparse vectors."""
    # Find common tokens
    common = set(v1.keys()) & set(v2.keys())
    if not common:
        return 0.0

    dot = sum(v1[t] * v2[t] for t in common)
    norm1 = sum(v * v for v in v1.values()) ** 0.5
    norm2 = sum(v * v for v in v2.values()) ** 0.5

    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def load_replies(data_dir: str = "data") -> None:
    """Load quick replies and learned replies from disk."""
    global _quick_replies, _learned_replies, _idf

    qr_path = os.path.join(data_dir, "quick_replies.json")
    lr_path = os.path.join(data_dir, "learned_replies.json")

    if not os.path.exists(qr_path):
        from src.duoke_reply.matcher import _default_quick_replies as dqr
        _quick_replies = dqr()
        os.makedirs(data_dir, exist_ok=True)
        save_quick_replies(data_dir)
    else:
        with open(qr_path, "r", encoding="utf-8") as f:
            _quick_replies = json.load(f)

    if os.path.exists(lr_path):
        with open(lr_path, "r", encoding="utf-8") as f:
            _learned_replies = json.load(f)
    else:
        _learned_replies = {}

    # Build IDF from all trigger phrases
    all_docs = []
    for data in _quick_replies.values():
        for trigger in data.get("triggers", []):
            all_docs.append(_tokenize(trigger))
    for data in _learned_replies.values():
        for trigger in data.get("triggers", []):
            all_docs.append(_tokenize(trigger))

    if all_docs:
        _idf = _compute_idf(all_docs)

    logger.info(f"Loaded {len(_quick_replies)} quick replies, {len(_learned_replies)} learned")


def match_reply(message: str, min_confidence: float = 0.15) -> Optional[Tuple[str, float, str]]:
    """Match customer message to best reply using TF-IDF + cosine similarity.

    Returns (reply_text, confidence, source) or None.
    source is "quick" or "learned"
    """
    msg_tokens = _tokenize(message)
    if not msg_tokens:
        return None
    msg_vec = _tfidf_vector(msg_tokens)

    best_score = -1.0
    best_reply = None
    best_source = None

    # Check quick replies
    for intent, data in _quick_replies.items():
        for trigger in data.get("triggers", []):
            trigger_tokens = _tokenize(trigger)
            trigger_vec = _tfidf_vector(trigger_tokens)
            score = _cosine_similarity(msg_vec, trigger_vec)
            if score > best_score:
                best_score = score
                best_reply = data.get("reply", "")
                best_source = "quick"

    # Check learned replies
    for intent, data in _learned_replies.items():
        for trigger in data.get("triggers", []):
            trigger_tokens = _tokenize(trigger)
            trigger_vec = _tfidf_vector(trigger_tokens)
            score = _cosine_similarity(msg_vec, trigger_vec)
            if score > best_score:
                best_score = score
                best_reply = data.get("reply", "")
                best_source = "learned"

    if best_score < min_confidence or best_reply is None:
        return None

    return (best_reply, float(best_score), best_source)


async def learn_reply(customer_message: str, your_reply: str,
                       data_dir: str = "data") -> None:
    """Learn a new reply from manual response."""
    global _learned_replies

    import hashlib
    intent_id = hashlib.sha256(customer_message.encode()).hexdigest()[:8]

    if intent_id not in _learned_replies:
        _learned_replies[intent_id] = {
            "triggers": [customer_message],
            "reply": your_reply
        }
    else:
        if customer_message not in _learned_replies[intent_id]["triggers"]:
            _learned_replies[intent_id]["triggers"].append(customer_message)
        _learned_replies[intent_id]["reply"] = your_reply

    save_learned_replies(data_dir)
    _rebuild_idf()
    logger.info(f"Learned new reply pattern: {intent_id}")


def _rebuild_idf() -> None:
    """Rebuild IDF after learning new replies."""
    global _idf
    all_docs = []
    for data in _quick_replies.values():
        for trigger in data.get("triggers", []):
            all_docs.append(_tokenize(trigger))
    for data in _learned_replies.values():
        for trigger in data.get("triggers", []):
            all_docs.append(_tokenize(trigger))
    if all_docs:
        _idf = _compute_idf(all_docs)


def save_quick_replies(data_dir: str = "data") -> None:
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "quick_replies.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(_quick_replies, f, ensure_ascii=False, indent=2)


def save_learned_replies(data_dir: str = "data") -> None:
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "learned_replies.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(_learned_replies, f, ensure_ascii=False, indent=2)


def _default_quick_replies() -> dict:
    """Default Indonesian quick reply templates."""
    return {
        "greeting": {
            "triggers": ["halo", "hi", "selamat pagi", "selamat siang", "selamat malam", "pagi", "siang", "malam", "permisi"],
            "reply": "Halo Kak! Ada yang bisa kami bantu? 😊"
        },
        "stock_available": {
            "triggers": ["ada stock", "ready", "ready kah", "ada barang", "masih ada", "tersedia"],
            "reply": "Ready Kak, bisa langsung order ya. Stok masih tersedia."
        },
        "stock_empty": {
            "triggers": ["kosong", "habis", "tidak ada", "sold out", "out of stock"],
            "reply": "Maaf Kak, untuk produk ini sedang kosong. Silakan cek produk lainnya ya."
        },
        "price": {
            "triggers": ["harga", "berapa", "mahal", "murah", "nego", "diskon"],
            "reply": "Harga sudah sesuai yang tertera di produk ya Kak. Kualitas kami jamin sesuai deskripsi."
        },
        "shipping": {
            "triggers": ["ongkir", "pengiriman", "sampai", "lama", "kirim", "ekspedisi", "berapa lama"],
            "reply": "Estimasi pengiriman 3-7 hari kerja tergantung lokasi Kak. Kami packing aman dan rapi."
        },
        "order_status": {
            "triggers": ["pesanan saya", "order", "status", "tracking", "resi", "nomor resi", "cek pesanan"],
            "reply": "Untuk pengecekan pesanan, silakan cek di menu Pesanan Saya ya Kak. Resi akan otomatis terupdate."
        },
        "thank_you": {
            "triggers": ["terima kasih", "makasih", "thanks", "thx", "tq", "ok", "oke", "sip"],
            "reply": "Sama-sama Kak! Terima kasih sudah order. Jangan lupa kasih bintang 5 ya ⭐⭐⭐⭐⭐"
        },
        "complaint": {
            "triggers": ["rusak", "cacat", "tidak sesuai", "salah", "komplain", "refund", "return"],
            "reply": "Mohon maaf atas ketidaknyamanannya Kak. Silakan kirim foto produk yang diterima, kami akan bantu proses selanjutnya."
        },
        "size_guide": {
            "triggers": ["ukuran", "size", "besar", "kecil", "panjang", "lebar", "cm", "dimensi"],
            "reply": "Detail ukuran sudah tercantum di deskripsi produk ya Kak. Silakan dicek sebelum order."
        },
        "color_variant": {
            "triggers": ["warna", "color", "variasi", "pilihan", "varian"],
            "reply": "Silakan pilih variasi yang tersedia di halaman produk ya Kak. Stok real-time sesuai pilihan."
        }
    }
