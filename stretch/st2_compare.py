"""ST2: so có cặp bản trước ST2 (model đề xuất số tiền) với product/ hiện tại (code tính tiền).

    python stretch/st2_compare.py        ghi results/stretch_st2.json

Bản trước ST2 lấy thẳng từ git (commit BEFORE), nên kết quả tái hiện được.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice                                      # noqa: E402
from logix.harness import PART_ORDER, load_parts, run_slice           # noqa: E402
from starter.attribution import failure_table                         # noqa: E402
from starter.compare import mcnemar_exact_p, paired_table             # noqa: E402
from starter.full_chain import summarize_runs                         # noqa: E402

BEFORE = "067045c"
SLICES = {"my_slice": LAB / "data" / "my_slice", "P1": LAB / "tests" / "fixtures" / "P1",
          "P2": LAB / "tests" / "fixtures" / "P2"}
KEYS = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "cost_per_solved_vnd", "total_cost_vnd")


def load_before(tmp: Path) -> dict:
    pkg = tmp / "product_before_st2"
    pkg.mkdir()
    for name in ("__init__", *PART_ORDER):
        src = subprocess.run(["git", "show", f"{BEFORE}:product/{name}.py"], cwd=LAB, check=True,
                             capture_output=True).stdout
        (pkg / f"{name}.py").write_bytes(src)
    sys.path.insert(0, str(tmp))
    return load_parts("product_before_st2")


def main() -> None:
    out, fixed, broken = {"before_commit": BEFORE, "slices": {}}, 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        versions = {"before": load_before(Path(tmp)), "after": load_parts("product")}
        for name, path in SLICES.items():
            pack, row, ok = load_slice(path), {}, {}
            for ver, parts in versions.items():
                traces = run_slice(pack, parts)
                summary = summarize_runs(traces)
                ok[ver] = summary["case_pass_hat_k"]
                row[ver] = {**{k: summary[k] for k in KEYS}, "labels": failure_table(traces)}
            # chỉ bản ST2 ghi lại lượt model đề xuất lệch; traces lúc này là của bản "after"
            row["after"]["model_mismatch_runs"] = sum("model đề xuất lệch" in t["steps"]["decision"]["reason"]
                                                      for t in traces)
            row["paired"] = paired_table(ok["before"], ok["after"])
            row["mcnemar_p"] = round(mcnemar_exact_p(row["paired"]["fixed"], row["paired"]["broken"]), 6)
            fixed, broken = fixed + row["paired"]["fixed"], broken + row["paired"]["broken"]
            out["slices"][name] = row
    out["pooled"] = {"n_cases": 40 * len(SLICES), "fixed": fixed, "broken": broken,
                     "mcnemar_p": round(mcnemar_exact_p(fixed, broken), 6)}
    (LAB / "results" / "stretch_st2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
