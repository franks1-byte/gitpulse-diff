"""Myers O(ND) diff algorithm, unified diff formatter, 3-way merge, and HTML report."""
from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Edit:
    op: Literal["equal", "insert", "delete"]
    line: str
    a_idx: int | None
    b_idx: int | None


def myers_diff(a: list[str], b: list[str]) -> list[Edit]:
    """Compute shortest edit script between sequences `a` and `b` using Myers' O(ND) algorithm."""
    n, m = len(a), len(b)
    max_d = n + m
    if max_d == 0:
        return []

    v: dict[int, int] = {1: 0}
    trace: list[dict[int, int]] = []

    for d in range(max_d + 1):
        trace.append(dict(v))
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
                x = v[k + 1]
            else:
                x = v[k - 1] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            v[k] = x
            if x >= n and y >= m:
                return _backtrack(a, b, trace, d)
    return []


def _backtrack(a: list[str], b: list[str], trace: list[dict[int, int]], d_final: int) -> list[Edit]:
    x, y = len(a), len(b)
    edits: list[Edit] = []
    for d in range(d_final, -1, -1):
        v = trace[d]
        k = x - y
        if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = v[prev_k]
        prev_y = prev_x - prev_k

        while x > prev_x and y > prev_y:
            x -= 1
            y -= 1
            edits.append(Edit("equal", a[x], x, y))

        if d > 0:
            if x > prev_x:
                x -= 1
                edits.append(Edit("delete", a[x], x, None))
            elif y > prev_y:
                y -= 1
                edits.append(Edit("insert", b[y], None, y))

    edits.reverse()
    return edits


def unified_diff(a_text: str, b_text: str, from_name: str = "a", to_name: str = "b", context: int = 3) -> str:
    a = a_text.splitlines()
    b = b_text.splitlines()
    edits = myers_diff(a, b)
    if all(e.op == "equal" for e in edits):
        return ""

    lines = [f"--- {from_name}", f"+++ {to_name}"]
    changed = [i for i, e in enumerate(edits) if e.op != "equal"]
    # Group changed indices into hunks within `2 * context`
    hunks: list[tuple[int, int]] = []
    for idx in changed:
        start = max(0, idx - context)
        end = min(len(edits), idx + context + 1)
        if hunks and start <= hunks[-1][1]:
            hunks[-1] = (hunks[-1][0], end)
        else:
            hunks.append((start, end))

    for start, end in hunks:
        chunk = edits[start:end]
        a_start = next((e.a_idx + 1 for e in chunk if e.a_idx is not None), 1)
        b_start = next((e.b_idx + 1 for e in chunk if e.b_idx is not None), 1)
        a_len = sum(1 for e in chunk if e.op in ("equal", "delete"))
        b_len = sum(1 for e in chunk if e.op in ("equal", "insert"))
        lines.append(f"@@ -{a_start},{a_len} +{b_start},{b_len} @@")
        for e in chunk:
            prefix = " " if e.op == "equal" else "-" if e.op == "delete" else "+"
            lines.append(f"{prefix}{e.line}")
    return "\n".join(lines) + "\n"


def merge3(base_text: str, ours_text: str, theirs_text: str, ours_label: str = "OURS", theirs_label: str = "THEIRS") -> tuple[str, int]:
    """Line-level 3-way merge returning (merged_text, conflict_count)."""
    base = base_text.splitlines()
    ours = ours_text.splitlines()
    theirs = theirs_text.splitlines()

    def _changes_by_base(target: list[str]) -> dict[int, tuple[int, list[str]]]:
        """Map base_start_idx -> (base_end_idx, replacement_lines)."""
        edits = myers_diff(base, target)
        changes: dict[int, tuple[int, list[str]]] = {}
        i = 0
        b_pos = 0
        while i < len(edits):
            if edits[i].op == "equal":
                b_pos += 1
                i += 1
                continue
            start_b = b_pos
            repl: list[str] = []
            while i < len(edits) and edits[i].op != "equal":
                if edits[i].op == "delete":
                    b_pos += 1
                else:
                    repl.append(edits[i].line)
                i += 1
            changes[start_b] = (b_pos, repl)
        return changes

    c_ours = _changes_by_base(ours)
    c_theirs = _changes_by_base(theirs)

    out: list[str] = []
    conflicts = 0
    pos = 0
    n = len(base)

    while pos <= n:
        o = c_ours.get(pos)
        t = c_theirs.get(pos)
        if o and t:
            o_end, o_lines = o
            t_end, t_lines = t
            if o_end == t_end and o_lines == t_lines:
                out.extend(o_lines)
                pos = o_end
            else:
                conflicts += 1
                end = max(o_end, t_end)
                out.append(f"<<<<<<< {ours_label}")
                out.extend(o_lines)
                out.append("=======")
                out.extend(t_lines)
                out.append(f">>>>>>> {theirs_label}")
                pos = end
            continue
        if o:
            o_end, o_lines = o
            out.extend(o_lines)
            pos = o_end
            continue
        if t:
            t_end, t_lines = t
            out.extend(t_lines)
            pos = t_end
            continue
        if pos < n:
            out.append(base[pos])
        pos += 1

    return "\n".join(out) + ("\n" if out else ""), conflicts


def render_html_diff(a_text: str, b_text: str, title: str = "Side-by-Side Diff") -> str:
    edits = myers_diff(a_text.splitlines(), b_text.splitlines())
    rows: list[str] = []
    for e in edits:
        lnum = "" if e.a_idx is None else str(e.a_idx + 1)
        rnum = "" if e.b_idx is None else str(e.b_idx + 1)
        left = html.escape(e.line) if e.op in ("equal", "delete") else ""
        right = html.escape(e.line) if e.op in ("equal", "insert") else ""
        cls_l = "del" if e.op == "delete" else ""
        cls_r = "ins" if e.op == "insert" else ""
        rows.append(
            f"<tr><td class='num'>{lnum}</td><td class='code {cls_l}'>{left}</td>"
            f"<td class='num'>{rnum}</td><td class='code {cls_r}'>{right}</td></tr>"
        )
    return (
        f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
        "<style>body{margin:0;font-family:ui-monospace,Consolas,monospace;background:#0d1117;color:#e6edf3}"
        "table{width:100%;border-collapse:collapse;font-size:13px}td{padding:2px 8px;white-space:pre}"
        ".num{width:48px;text-align:right;color:#6e7681;user-select:none;border-right:1px solid #21262d}"
        ".del{background:#f8514926}.ins{background:#2ea04326}</style></head>"
        f"<body><table>{''.join(rows)}</table></body></html>"
    )
