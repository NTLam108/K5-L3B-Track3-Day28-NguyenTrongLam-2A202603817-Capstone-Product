"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}            # "không" KHÔNG nằm ở đây: khi đọc mã nó là số 0
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê hát\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def _read_spoken(transcript: str, start: int, pos: int) -> tuple[str | None, str]:
    """Đọc các chữ số sau "đê hát". Chưa đủ 3 chữ số -> (None, "")."""
    digits, prev = "", ""
    for tok in _TOKEN.finditer(transcript, pos):
        word = tok.group(0).lower()
        if word == "không" and prev == "à":      # "à không, ...": khách phủ định, không phải số 0
            break
        if word in WORD2DIGIT:
            digits += WORD2DIGIT[word]
            if len(digits) == 3:
                return f"DH-{digits}", transcript[start:tok.end()]
        elif word not in FILLERS:
            break
        prev = word
    return None, ""


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    # Khách có thể tự sửa mã trong cùng cuộc gọi: lấy lần nhắc mã SAU CÙNG, dù viết hay đọc bằng lời.
    # Lần cuối đọc dở thì hỏi lại, không quay về mã mà khách vừa bỏ.
    mentions = [(m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)) for m in _WRITTEN.finditer(transcript)]
    for m in _SPOKEN.finditer(transcript):
        order_id, evidence = _read_spoken(transcript, m.start(), m.end())
        mentions.append((m.start(), order_id, 0.8, evidence))
    if mentions:
        _, order_id, confidence, evidence = max(mentions, key=lambda x: x[0])
        if order_id:
            out.update(order_id=order_id, confidence=confidence, evidence=evidence, ask_back=False)
    return out
