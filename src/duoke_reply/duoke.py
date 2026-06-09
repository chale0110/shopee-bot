"""Duoke auto-reply with Excel-based quick reply mapping."""
import time, random, json, os, re
from typing import Optional, List, Tuple
from loguru import logger
import pyautogui
from src.browser.zhanfu import ZhanfuBrowser
from src.anti_detect.humanize import human_click, human_type, random_pause
from src.notifier.telegram import Notifier
from src.coords import get_coord

# Load mapping once
_qr_map: dict = {}
_qr_texts: List[str] = []
_qr_titles: List[str] = []
_qr_embeddings: list = []

GROUP_KEYWORDS = {
    "购买": ["beli", "order", "pesan", "harga", "stock", "ready", "produk", "tersedia",
             "barang", "murah", "diskon", "nego", "cod", "ukuran", "size", "warna",
             "color", "variasi", "video", "call", "asli", "original", "samsung",
             "garansi", "kualitas", "bahan", "material", "berat", "gram", "kg"],
    "发货": ["ongkir", "kirim", "pengiriman", "sampai", "lama", "ekspedisi",
             "berapa", "hari", "kapan", "dikirim", "resi", "tracking",
             "jne", "jnt", "sicepat", "anteraja", "pos"],
    "售后": ["rusak", "return", "garansi", "bantuan", "masalah", "error", "mati",
             "baterai", "hidup", "reset", "password", "lupa", "sim", "kartu",
             "sinyal", "download", "aplikasi", "setting", "nyala", "charge",
             "charging", "tidak bisa", "gak bisa", "kenapa", "kok", "bug"],
    "评价": ["bintang", "review", "ulasan", "terima", "kasih", "makasih", "puas",
             "bagus", "suka", "foto", "gambar", "testimoni", "kualitas bagus",
             "mantap", "top", "recommended", "oke banget"],
    "退货": ["return", "refund", "kembali", "uang", "tukar", "ganti", "balik",
             "cancel", "batalkan", "tidak jadi", "salah beli", "salah pesan",
             "kecewa", "mengecewakan"],
}


def _char_ngrams(text: str, n: int = 3) -> set:
    """Character-level n-grams, works for any language."""
    s = text.lower().strip()
    return {s[i:i+n] for i in range(len(s)-n+1)}

def _jaccard(a: set, b: set) -> float:
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)

def _load_qr_map():
    global _qr_map, _qr_texts, _qr_titles, _qr_embeddings
    if _qr_map: return
    # __file__ = src/duoke_reply/duoke.py → up 3 levels = project root
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "duoke_qr_map.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            _qr_map = json.load(f)
    # Pre-build boosted keyword weights per group
    import math
    N = len(_qr_map)
    # Compute IDF for all words across all replies
    from collections import Counter
    df = Counter()
    all_reply_words = []
    for t in _qr_map:
        words = _qr_map[t]["reply"].lower().split()
        words = {w.strip('.,!?;:()[]"\'') for w in words if len(w) > 2}
        all_reply_words.append(words)
        for w in words: df[w] += 1

    titles = list(_qr_map.keys())
    texts = [_qr_map[t]["reply"] for t in titles]
    groups = [_qr_map[t].get("group", "") for t in titles]
    # Build keyword sets with IDF + group boost
    embeddings = []
    for title, group in zip(titles, groups):
        # Base words from reply text with IDF weighting
        reply_words = _qr_map[title]["reply"].lower().split()
        reply_words = {w.strip('.,!?;:()[]"\'') for w in reply_words if len(w) > 2}
        scored = {}
        for w in reply_words:
            scored[w] = math.log(N / (df.get(w, 1)))  # IDF weight
        # Group keyword boost: group trigger words get +2.0 weight
        group_kws = GROUP_KEYWORDS.get(group, [])
        for kw in group_kws:
            if kw in scored:
                scored[kw] += 3.0  # heavy boost for group-specific keywords
            # Also add as bonus even if not in reply
            scored[kw] = max(scored.get(kw, 0), 2.0)
        embeddings.append(scored)
    logger.debug(f"Built keyword sets for {len(titles)} replies with group boost")
    _qr_titles.clear(); _qr_titles.extend(titles)
    _qr_texts.clear(); _qr_texts.extend(texts)
    _qr_embeddings.clear(); _qr_embeddings.extend(embeddings)
    logger.info(f"Loaded {len(_qr_map)} Duoke quick replies")

class DuokeReply:
    def __init__(self, browser, notifier, config):
        _load_qr_map()
        self.browser = browser; self.notifier = notifier
        self.config = config.get("duoke", {})
        self.poll_min = self.config.get("poll_interval_min", 5)
        self.poll_max = self.config.get("poll_interval_max", 15)
        self.ws = self.config.get("work_hours_start", "08:00")
        self.we = self.config.get("work_hours_end", "23:00")
        self.max_ph = self.config.get("max_replies_per_hour", 30)
        self.min_conf = self.config.get("min_confidence", 0.15)
        self.rc = 0; self.lr_time = time.time()

    def is_work_time(self):
        from datetime import datetime
        n = datetime.now(); cur = n.hour*60 + n.minute
        sh, sm = map(int, self.ws.split(":")); eh, em = map(int, self.we.split(":"))
        return sh*60+sm <= cur <= eh*60+em

    def check_rate(self):
        if time.time() - self.lr_time > 3600: self.rc = 0; self.lr_time = time.time()
        return self.rc < self.max_ph

    def _ocr_text(self, x, y, w, h) -> str:
        try:
            import pytesseract
            return pytesseract.image_to_string(pyautogui.screenshot(region=(x,y,w,h))).strip()
        except: return ""

    def _ocr_lines(self, x, y, w, h) -> List[Tuple[str, Tuple[int,int]]]:
        """OCR panel, return (text, send_button_pos) for each quick reply entry."""
        try:
            import pytesseract
            img = pyautogui.screenshot(region=(x, y, w, h))
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            results = []
            for i in range(len(data["text"])):
                t = data["text"][i].strip()
                if len(t) > 1:
                    cy = y + data["top"][i] + data["height"][i]//2
                    results.append((t, (x+w+15, cy)))
            return results
        except: return []

    def _read_msg(self):
        c = get_coord("duoke_chat_area"); s = get_coord("duoke_chat_area_size")
        if not c: return None
        x, y = c; w, h = (s[0],s[1]) if s else (600,400)
        return self._ocr_text(x, y, w, h)

    def _match_quick_reply(self, customer_msg: str) -> Optional[str]:
        """Two-step match: first classify group, then best reply within group."""
        if not _qr_texts: return None
        if not customer_msg.strip(): return None
        msg_words = {w.strip('.,!?;:()[]"\'') for w in customer_msg.lower().split() if len(w) > 1}
        if not msg_words: return None

        groups = [_qr_map[title].get("group", "") for title in _qr_titles]

        # Step 1: classify which group this message belongs to
        best_group = None
        best_group_score = -1.0
        for g in set(groups):
            if not g: continue
            gk = GROUP_KEYWORDS.get(g, [])
            matched = [w for w in msg_words if w in gk]
            if matched:
                score = len(matched) / len(msg_words)
                if score > best_group_score:
                    best_group_score = score
                    best_group = g

        # Step 2: within the matched group, find best quick reply
        if best_group:
            candidates = [(i, _qr_embeddings[i]) for i, g in enumerate(groups) if g == best_group]
        else:
            candidates = [(i, e) for i, e in enumerate(_qr_embeddings)]

        best_idx, best_score = -1, -1.0
        for i, weighted in candidates:
            if not weighted: continue
            overlap = msg_words & set(weighted.keys())
            if not overlap: continue
            score = sum(weighted.get(w, 0) for w in overlap) / len(msg_words)
            if score > best_score:
                best_score, best_idx = score, i

        if best_score >= 0.5 and best_idx >= 0:
            logger.info(f"Match [{best_group}]: '{_qr_titles[best_idx]}' ({best_score:.2f})")
            return _qr_titles[best_idx]
        logger.debug(f"No match (best={best_score:.2f}, group={best_group})")
        return None

    def _click_qr_send(self, title: str, ocr_entries):
        """Find the OCR entry matching the Chinese title and click its send button."""
        for ocr_text, pos in ocr_entries:
            # Fuzzy match: if OCR text contains the title or vice versa
            if title in ocr_text or ocr_text in title or self._fuzzy_match(title, ocr_text):
                human_click(*pos); time.sleep(random.uniform(0.3, 0.6))
                self.rc += 1; logger.info(f"Clicked: '{ocr_text}' at {pos}")
                return True
        return False

    def _fuzzy_match(self, a, b):
        """Check if two strings share significant characters."""
        sa, sb = set(a), set(b)
        return len(sa & sb) / max(len(sa), len(sb)) > 0.5 if sa and sb else False

    def _manual(self, text):
        c = get_coord("duoke_input_box")
        if c: human_click(*c); time.sleep(0.2)
        human_type(text); time.sleep(random.uniform(0.5, 1))
        s = get_coord("duoke_btn_send")
        if s: human_click(*s)
        else: pyautogui.press("enter")
        self.rc += 1

    def process_cycle(self):
        if not self.is_work_time(): return
        if not self.check_rate(): return
        try:
            if not self.browser.ensure_focused("Duoke"): return
            msg = self._read_msg()
            if not msg or len(msg) < 2: return
            logger.info(f"Customer: {msg[:80]}")

            # 1. Match against 53 Duoke quick replies (Indonesian semantic)
            matched_title = self._match_quick_reply(msg)

            if matched_title:
                # 2. OCR the quick reply panel
                entries = self._ocr_qr_panel()
                if entries:
                    # 3. Find matched title in OCR and click its send button
                    if self._click_qr_send(matched_title, entries):
                        random_pause(0.05, 1, 3); return

            # Fallback: notify user
            logger.info(f"No match: {msg[:80]}")
            self.notifier.notify_unmatched_sync("Customer", msg)
        except Exception as e:
            logger.error(f"Cycle: {e}")

    def _ocr_qr_panel(self):
        p = get_coord("duoke_qr_panel"); s = get_coord("duoke_qr_panel_size")
        if not p: return []
        x, y = p; w, h = (s[0],s[1]) if s else (300,400)
        return self._ocr_lines(x, y, w, h)

    def run_loop(self):
        logger.info("Duoke started")
        while True:
            try:
                if self.is_work_time(): self.process_cycle()
                time.sleep(random.randint(self.poll_min, self.poll_max))
            except KeyboardInterrupt: break
            except Exception as e: logger.error(f"Loop: {e}"); time.sleep(60)
