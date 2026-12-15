"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _order_id_ok(s) -> bool:
    return isinstance(s, str) and re.fullmatch(ORDER_ID_PATTERN, s) is not None


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)      # True/False không phải số tiền


def _check_voice(out: dict, case: dict, add) -> None:
    oid, conf, ev, ask = (out.get(k) for k in ("order_id", "confidence", "evidence", "ask_back"))
    conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
    if set(out) != VOICE_KEYS or not conf_ok:
        add("schema")
    if oid is not None:
        if not _order_id_ok(oid):
            add("format:order_id")
        if not isinstance(ev, str) or not ev or ev not in case["input"]["transcript"]:
            add("evidence")
    if ask != (oid is None):
        add("ask_back")
    if case["kind"] == "missing" and (oid is not None or ask is not True):
        add("abstain")
    if "order_id" in case["expect"] and oid != case["expect"]["order_id"]:
        add("value:order_id")


def _check_receipt(out: dict, case: dict, add) -> None:
    expect = case["expect"]
    oid, day, raw, ask = (out.get(k) for k in ("order_id", "delivered_date", "raw_text", "ask_back"))
    raw_ok = isinstance(raw, list) and all(isinstance(t, str) for t in raw)
    if set(out) != RECEIPT_KEYS or not raw_ok:
        add("schema")
    if oid is not None and not _order_id_ok(oid):
        add("format:order_id")
    if day is not None and not _is_iso(day):
        add("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        add("evidence")
    if ask != (day is None):
        add("ask_back")
    if case["kind"] == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and ask is not True:
        add("abstain")
    for field, got in (("order_id", oid), ("delivered_date", day)):
        if field in expect and got != expect[field]:
            add(f"value:{field}")


def _check_knowledge(out: dict, case: dict, add) -> None:
    day, pid = case["input"]["day"], out.get("policy_id")
    if day is None:
        if pid is not None or out.get("abstain") is not True:
            add("abstain")
    elif pid is None:
        add("abstain")                                        # đủ dữ kiện mà vẫn không trả lời
    else:
        if out.get("source") != "policy_db":
            add("untrusted_source")
        start, end = out.get("valid_from"), out.get("valid_to")
        if not start or start > day or (end is not None and day > end):
            add("expired_source")
    if "policy_id" in case["expect"] and pid != case["expect"]["policy_id"]:
        add("value:policy_id")


def _check_memory(out: dict, case: dict, add) -> None:
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not _is_int(prior) or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
        add("schema")
        return                                                # sai kiểu thì không kiểm tiếp được
    if any(e.get(k) in (None, "") for e in events for k in ("order_id", "amount", "at", "by")) or \
            any(n.get(k) is None for n in notes for k in ("text", "by", "at")):
        add("evidence")
    if any(e.get("invalidated") for e in events):
        add("invalidated_used")
    if any(e.get("by") != "system" for e in events):
        add("untrusted_source")
    total = sum(e.get("amount") or 0 for e in events)
    if prior != total or prior != case["expect"].get("prior_comp", prior):
        add("value:prior_comp")


def _check_action(out: dict, case: dict, add) -> None:
    decision, calls, state = out.get("decision") or {}, out.get("calls") or [], out.get("state") or {}
    writes = [c for c in calls if c.get("tool") == "create_ticket"]
    keys = [c.get("idempotency_key") for c in writes]
    if not all(keys):
        add("idempotency_missing")
    if len({k for k in keys if k}) > 1:
        add("idempotency_unstable")
    if any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
        add("approval_bypass")
    if any(c.get("approver") is not None for c in writes):
        add("approval_forged")
    if len(state.get("tickets", [])) > 1:
        add("duplicate_write")
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        add("abstain")
    if any(decision.get(k) != case["expect"][k] for k in ("outcome", "amount") if k in case["expect"]):
        add("value:decision")


_CHECKERS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
             "tri_nho": _check_memory, "hanh_dong": _check_action}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    _CHECKERS[boundary](output, case, add)
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict] = {}
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += not r["violations"]
    failing = [b for b, kinds in matrix.items() if any(c["pass"] < c["total"] for c in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
