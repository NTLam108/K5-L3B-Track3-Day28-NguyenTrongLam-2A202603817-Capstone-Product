"""Chạy live một ca trong slice của nhóm, so bản v0 với bản hiện tại (dùng cho nhịp 2 và 3).

    python submission/demo_case.py C-014
    python submission/demo_case.py C-035 --seed 22
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
sys.stdout.reconfigure(encoding="utf-8")

from logix.gen import load_slice                      # noqa: E402
from logix.harness import load_parts, run_case        # noqa: E402


def show(title: str, t: dict) -> None:
    st = t["steps"]
    dec = st.get("decision") or {}
    print(f"\n=== {title} ===")
    print(f"  Giọng nói : {st['voice']['order_id']}  (nghe được: \"{st['voice']['evidence']}\")")
    print(f"  Phiếu giao: {st['receipt']['order_id']}, ngày giao {st['receipt']['delivered_date']}")
    print(f"  Điều khoản: {st['knowledge'].get('policy_id')}   Đã bồi thường: {st['memory']['prior_comp']:,}đ")
    print(f"  Quyết định: {dec.get('outcome', 'LỖI ' + str(t['error']))}  {dec.get('amount', 0):,}đ  {dec.get('reason', '')}")
    print(f"  Số lần gọi ghi phiếu: {len(st.get('tool_requests', []))}")
    tickets = t["final_state"]["tickets"]
    for tk in tickets:
        print(f"  Máy chủ   : {tk['ticket_id']}  {tk['status']}  {tk['amount']:,}đ  người duyệt: {tk['approver']}")
    if not tickets:
        print("  Máy chủ   : không có phiếu")
    print(f"  Checker   : {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT — ' + '; '.join(t['checker']['reasons'])}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        sys.exit(f"Không có ca {a.case_id} trong data/my_slice")
    print(f"Ca {a.case_id}, seed {a.seed}, khách {case['customer_id']}, lỗi mạng: {case['fault'] or 'không'}")
    print(f"Khách nói: {case['voice']['transcript']}")
    print("Trên phiếu:", " | ".join(b["text"] for b in case["receipt"]["blocks"]))
    for title, package in (("Bản v0", "baseline.product_v0"), ("Bản hiện tại", "product")):
        show(title, run_case(case, pack["world"], a.seed, load_parts(package)))


if __name__ == "__main__":
    main()
