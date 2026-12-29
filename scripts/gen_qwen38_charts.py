#!/usr/bin/env python3
"""Generate dark-theme SVG charts for Qwen3.8-Flash-Next Radiance r9700-v3.1.0."""

import html
from pathlib import Path
import xml.etree.ElementTree as ET

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0d1117"
CARD = "#161b22"
GRID = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
BLUE = "#58a6ff"
GREEN = "#3fb950"
AMBER = "#d29922"
PURPLE = "#bc8cff"
RED = "#f85149"
TEAL = "#39c5cf"
GRAY = "#484f58"

FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def svg_header(w: int, h: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">',
        f'  <rect width="{w}" height="{h}" rx="12" fill="{BG}"/>',
        f'  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="10" fill="{CARD}" stroke="{GRID}" stroke-width="1"/>',
        f'  <text x="42" y="54" fill="{TEXT}" font-size="20.5" font-weight="700">{html.escape(title)}</text>',
        f'  <text x="42" y="77" fill="{MUTED}" font-size="12.0">{html.escape(subtitle)}</text>',
    ]


def write_svg(name: str, lines: list[str]) -> Path:
    lines.append("</svg>")
    out = OUT_DIR / name
    text = "\n".join(lines) + "\n"
    for bad in ("NaN", "undefined", "5975WX", "5975wx"):
        if bad in text:
            raise ValueError(f"Forbidden token {bad!r} found in {name}")
    out.write_text(text, encoding="utf-8")
    ET.parse(out)
    return out


def assert_bar_baseline(by: float, bh: float, baseline_y: float) -> None:
    if abs((by + bh) - baseline_y) > 0.05:
        raise AssertionError(f"Bar bottom {by + bh:.2f} != baseline {baseline_y:.2f}")


def chart_decode_progression() -> Path:
    w, h = 1120, 560
    s = svg_header(
        w,
        h,
        "Qwen3.8-Flash-Next IQR-V4 Decode Throughput (Dual R9700 gfx1201)",
        "Verified v3.0.0: 200K/seqs=8 vs 512K YaRN-2x/seqs=2 multi-turn | v3.1.0* Track-4 GPU pending (no fabricated tok/s) | Higher is better ↑",
    )

    x0, y0, pw, ph = 86, 132, 680, 300
    baseline_y = y0 + ph
    ymax = 520.0

    for tick in [0, 100, 200, 300, 400, 500]:
        ty = baseline_y - (tick / ymax) * ph
        s.append(f'  <line x1="{x0}" y1="{ty:.1f}" x2="{x0 + pw}" y2="{ty:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'  <text x="{x0 - 12}" y="{ty + 4:.1f}" fill="{MUTED}" font-size="11.5" text-anchor="end">{tick}</text>')

    s.append(
        f'  <text x="36" y="{y0 + ph / 2:.1f}" fill="{MUTED}" font-size="12" text-anchor="middle" '
        f'transform="rotate(-90 36 {y0 + ph / 2:.1f})">tok/s</text>'
    )

    groups = [
        {
            "label": "v3.0.0 — 200K",
            "sub": "seqs=8, i8 KV, exact",
            "cx": x0 + 135,
            "bars": [
                ("c=4 agg", 459.75, GREEN, "459.75"),
                ("c=1", 236.94, BLUE, "236.94"),
                ("cardclock", 215.90, TEAL, "215.9"),
                ("c=4/strm", 114.94, PURPLE, "114.94"),
            ],
        },
        {
            "label": "v3.0.0 — 512K",
            "sub": "seqs=2, 132K-138K ctx",
            "cx": x0 + 380,
            "bars": [
                ("live low", 197.10, BLUE, "197.1"),
                ("live high", 265.80, GREEN, "265.8"),
            ],
        },
    ]

    bar_w = 34.0
    gap = 10.0

    # Highlight v3.0.0 512K active column
    s.append(
        f'  <rect x="{x0 + 278}" y="{y0 - 6}" width="204" height="{ph + 10}" rx="8" fill="#172b20" opacity="0.35"/>'
    )

    for g in groups:
        bars = g["bars"]
        total_w = len(bars) * bar_w + (len(bars) - 1) * gap
        gx = g["cx"] - total_w / 2
        for i, (lbl, val, col, val_txt) in enumerate(bars):
            bh = (val / ymax) * ph
            bx = gx + i * (bar_w + gap)
            by = baseline_y - bh
            assert_bar_baseline(by, bh, baseline_y)
            s.append(f'  <rect x="{bx:.2f}" y="{by:.2f}" width="{bar_w:.1f}" height="{bh:.2f}" rx="3" fill="{col}" opacity="0.93"/>')
            s.append(
                f'  <text x="{bx + bar_w / 2:.2f}" y="{by - 6:.2f}" fill="{TEXT}" font-size="9.0" '
                f'font-weight="700" text-anchor="middle">{val_txt}</text>'
            )
            s.append(
                f'  <text x="{bx + bar_w / 2:.2f}" y="{baseline_y + 15}" fill="{MUTED}" font-size="8.6" '
                f'text-anchor="middle">{html.escape(lbl)}</text>'
            )
        s.append(
            f'  <text x="{g["cx"]}" y="{baseline_y + 34}" fill="{GREEN if "512K" in g["label"] else TEXT}" '
            f'font-size="11.8" font-weight="700" text-anchor="middle">{html.escape(g["label"])}</text>'
        )
        s.append(
            f'  <text x="{g["cx"]}" y="{baseline_y + 49}" fill="{MUTED}" font-size="9.8" '
            f'text-anchor="middle">{html.escape(g["sub"])}</text>'
        )

    # Bracket note on live 512K range
    s.append(f'  <text x="{x0 + 380}" y="{y0 + 18}" fill="{GREEN}" font-size="10.2" font-weight="600" text-anchor="middle">95.81 s cold load</text>')
    s.append(f'  <text x="{x0 + 380}" y="{y0 + 33}" fill="{MUTED}" font-size="9.2" text-anchor="middle">0 warnings / errors</text>')

    # Dashed v3.1.0* Track-4 pending slot (NO fabricated tok/s)
    px = x0 + 506
    pw_slot = 160
    s.append(
        f'  <rect x="{px}" y="{y0 + 14}" width="{pw_slot}" height="{ph - 14}" rx="8" '
        f'fill="#211d12" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="6,4" opacity="0.95"/>'
    )
    scx = px + pw_slot / 2
    slot_lines = [
        ("Track-4 GPU", 11.2, AMBER, "700"),
        ("pending", 11.2, AMBER, "700"),
        ("DecodeCache /", 9.6, TEXT, "600"),
        ("VisionCache", 9.6, TEXT, "600"),
        ("THINK_MAX_FRAC=0.75", 8.9, TEAL, "600"),
        ("hes=3@384", 9.1, TEAL, "600"),
        ("ct_on() guard", 9.1, PURPLE, "600"),
        ("O(1) SchemaCache", 9.1, BLUE, "600"),
        ("No fabricated tok/s", 8.8, MUTED, "400"),
    ]
    sy = y0 + 62
    for txt, fsz, col, fw in slot_lines:
        s.append(f'  <text x="{scx}" y="{sy}" fill="{col}" font-size="{fsz}" font-weight="{fw}" text-anchor="middle">{html.escape(txt)}</text>')
        sy += 23
    s.append(f'  <text x="{scx}" y="{baseline_y + 34}" fill="{AMBER}" font-size="11.8" font-weight="700" text-anchor="middle">v3.1.0*</text>')
    s.append(f'  <text x="{scx}" y="{baseline_y + 49}" fill="{MUTED}" font-size="9.8" text-anchor="middle">commit f606d246</text>')

    # Right telemetry panel
    rx, ry, rw, rh = 800, 126, 278, 340
    s.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{BG}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'  <text x="{rx + 18}" y="{ry + 28}" fill="{TEXT}" font-size="12.5" font-weight="700">Verified v3.0.0 Telemetry</text>')
    s.append(f'  <line x1="{rx + 16}" y1="{ry + 38}" x2="{rx + rw - 16}" y2="{ry + 38}" stroke="{GRID}" stroke-width="1"/>')

    tel_rows = [
        ("cardclock eng", "215.9 tok/s", TEAL),
        ("Step latency", "10.81 ms/step", BLUE),
        ("MTP accept rate", "0.498", GREEN),
        ("R9700 clocks", "3101 / 3105 MHz", TEXT),
        ("Power cap / UV", "235 W / -70 mV", TEXT),
        ("512K cold load", "95.81 s", GREEN),
    ]
    ty = ry + 62
    for k, v, col in tel_rows:
        s.append(f'  <text x="{rx + 18}" y="{ty}" fill="{MUTED}" font-size="10.4">{html.escape(k)}</text>')
        s.append(f'  <text x="{rx + rw - 18}" y="{ty}" fill="{col}" font-size="10.8" font-weight="700" text-anchor="end">{html.escape(v)}</text>')
        ty += 25

    s.append(f'  <line x1="{rx + 16}" y1="{ry + 210}" x2="{rx + rw - 16}" y2="{ry + 210}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'  <text x="{rx + 18}" y="{ry + 232}" fill="{AMBER}" font-size="11.5" font-weight="700">v3.1.0* Offline Gates (f606d246)</text>')
    gate_rows = [
        ("Rust workspace", "222 / 222 PASS"),
        ("vision_cache_test", "8 / 8 PASS"),
        ("sample_test", "135 / 135 PASS"),
        ("server_test", "221 / 221 PASS"),
        ("gbnf_test", "34 / 34 PASS"),
    ]
    gy = ry + 252
    for k, v in gate_rows:
        s.append(f'  <text x="{rx + 18}" y="{gy}" fill="{MUTED}" font-size="10.0">{html.escape(k)}</text>')
        s.append(f'  <text x="{rx + rw - 18}" y="{gy}" fill="{GREEN}" font-size="10.0" font-weight="700" text-anchor="end">{html.escape(v)}</text>')
        gy += 18

    # Legend
    legend = [
        ("c=4 aggregate / live high", GREEN),
        ("c=1 / live low", BLUE),
        ("cardclock eng", TEAL),
        ("c=4 per-stream", PURPLE),
        ("v3.1.0* pending slot", AMBER),
    ]
    lx = 86
    for lbl, col in legend:
        s.append(f'  <rect x="{lx}" y="502" width="11" height="11" rx="2.5" fill="{col}"/>')
        s.append(f'  <text x="{lx + 16}" y="511.5" fill="{TEXT}" font-size="10.4">{html.escape(lbl)}</text>')
        lx += len(lbl) * 6.5 + 36

    s.append(
        f'  <text x="86" y="532" fill="{MUTED}" font-size="9.6">'
        f'Source: verified v3.0.0 runs on srv02 (2x Xeon Platinum 8160, 750 GiB DDR4, 2x R9700 gfx1201, tp-wire: exact, state-cache-dtype: f32).</text>'
    )
    return write_svg("decode_progression.svg", s)


def chart_prefill_512k_scaling() -> Path:
    w, h = 1080, 500
    s = svg_header(
        w,
        h,
        "Cold Prefill Scaling (200K/seqs=8) & Warm 512K Prefix-Cache TTFT",
        "Verified v3.0.0 exact TP wire (Dual R9700 gfx1201, 235 W) | v3.1.0* adds prefault() barrier & 64 MiB chunking (Track-4 pending)",
    )

    # Left panel: Cold prefill tok/s (higher ↑)
    lx0, ly0, lpw, ph = 86, 136, 486, 250
    baseline_y = ly0 + ph
    ymax_p = 5000.0

    s.append(
        f'  <text x="{lx0 + lpw / 2}" y="114" fill="{TEXT}" font-size="13.2" font-weight="700" text-anchor="middle">'
        f'Cold Prefill — 200K/seqs=8 (tok/s, higher ↑)</text>'
    )
    for tick in [0, 1000, 2000, 3000, 4000, 5000]:
        ty = baseline_y - (tick / ymax_p) * ph
        s.append(f'  <line x1="{lx0}" y1="{ty:.1f}" x2="{lx0 + lpw}" y2="{ty:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'  <text x="{lx0 - 10}" y="{ty + 4:.1f}" fill="{MUTED}" font-size="10.8" text-anchor="end">{tick:,}</text>')

    p_bars = [
        ("4K ctx", "v3.0.0", 3636.3, BLUE),
        ("16K ctx", "v3.0.0", 4122.0, TEAL),
        ("64K ctx", "v3.0.0", 4178.9, GREEN),
    ]
    slot_w = lpw / 4.0
    bw = 54.0
    for i, (lbl, sub, val, col) in enumerate(p_bars):
        cx = lx0 + i * slot_w + slot_w / 2
        bh = (val / ymax_p) * ph
        bx = cx - bw / 2
        by = baseline_y - bh
        assert_bar_baseline(by, bh, baseline_y)
        s.append(f'  <rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.1f}" height="{bh:.2f}" rx="4" fill="{col}" opacity="0.93"/>')
        s.append(f'  <text x="{cx:.2f}" y="{by - 7:.2f}" fill="{TEXT}" font-size="10.5" font-weight="700" text-anchor="middle">{val:,.1f}</text>')
        s.append(f'  <text x="{cx:.2f}" y="{baseline_y + 19}" fill="{TEXT}" font-size="10.8" font-weight="700" text-anchor="middle">{html.escape(lbl)}</text>')
        s.append(f'  <text x="{cx:.2f}" y="{baseline_y + 34}" fill="{MUTED}" font-size="9.4" text-anchor="middle">{html.escape(sub)}</text>')

    # v3.1.0* pending slot in left panel
    vcx = lx0 + 3 * slot_w + slot_w / 2
    s.append(
        f'  <rect x="{vcx - 49:.1f}" y="{ly0 + 18}" width="98" height="{ph - 18}" rx="7" '
        f'fill="#211d12" stroke="{AMBER}" stroke-width="1.3" stroke-dasharray="5,4"/>'
    )
    for idx, (t, fsz, col, fw) in enumerate([
        ("Track-4", 10.0, AMBER, "700"),
        ("pending", 10.0, AMBER, "700"),
        ("prefault()", 8.8, TEAL, "600"),
        ("barrier", 8.8, TEAL, "600"),
        ("64 MiB", 8.8, TEXT, "600"),
        ("chunking", 8.8, TEXT, "600"),
    ]):
        s.append(f'  <text x="{vcx:.1f}" y="{ly0 + 78 + idx * 20}" fill="{col}" font-size="{fsz}" font-weight="{fw}" text-anchor="middle">{html.escape(t)}</text>')
    s.append(f'  <text x="{vcx:.1f}" y="{baseline_y + 19}" fill="{AMBER}" font-size="10.8" font-weight="700" text-anchor="middle">v3.1.0*</text>')
    s.append(f'  <text x="{vcx:.1f}" y="{baseline_y + 34}" fill="{MUTED}" font-size="9.4" text-anchor="middle">f606d246</text>')

    # Right panel: Warm prefix-cache hit TTFT (lower ↓)
    rx0, ry0, rpw = 656, 136, 378
    ymax_t = 2.5
    s.append(
        f'  <text x="{rx0 + rpw / 2}" y="114" fill="{TEXT}" font-size="13.2" font-weight="700" text-anchor="middle">'
        f'Warm 512K Prefix-Cache TTFT (s, lower ↓)</text>'
    )
    for tick in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]:
        ty = baseline_y - (tick / ymax_t) * ph
        s.append(f'  <line x1="{rx0}" y1="{ty:.1f}" x2="{rx0 + rpw}" y2="{ty:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'  <text x="{rx0 - 10}" y="{ty + 4:.1f}" fill="{MUTED}" font-size="10.8" text-anchor="end">{tick:.1f}s</text>')

    t_bars = [
        ("131K-135K Hit", "Live TTFT Low", 1.26, GREEN),
        ("131K-135K Hit", "Live TTFT High", 1.92, TEAL),
    ]
    tb_slot = rpw / 2.0
    tb_w = 78.0
    for i, (lbl, sub, val, col) in enumerate(t_bars):
        cx = rx0 + i * tb_slot + tb_slot / 2
        bh = (val / ymax_t) * ph
        bx = cx - tb_w / 2
        by = baseline_y - bh
        assert_bar_baseline(by, bh, baseline_y)
        s.append(f'  <rect x="{bx:.2f}" y="{by:.2f}" width="{tb_w:.1f}" height="{bh:.2f}" rx="4" fill="{col}" opacity="0.93"/>')
        s.append(f'  <text x="{cx:.2f}" y="{by - 8:.2f}" fill="{TEXT}" font-size="12.0" font-weight="700" text-anchor="middle">{val:.2f} s</text>')
        s.append(f'  <text x="{cx:.2f}" y="{baseline_y + 19}" fill="{TEXT}" font-size="10.4" font-weight="700" text-anchor="middle">{html.escape(sub)}</text>')
        s.append(f'  <text x="{cx:.2f}" y="{baseline_y + 34}" fill="{MUTED}" font-size="9.4" text-anchor="middle">{html.escape(lbl)}</text>')

    # Callout footer card spanning bottom
    s.append(f'  <rect x="42" y="432" width="996" height="40" rx="6" fill="{BG}" stroke="{GRID}" stroke-width="1"/>')
    s.append(
        f'  <text x="58" y="449" fill="{TEXT}" font-size="10.0">'
        f'Host Prefix Cache: 32.00 GiB (569,624 entries / 2,278,496 tok ≈ 4.35x 512K) persisted at /models/pcache-qwen38.bin | Cold load: 95.81 s</text>'
    )
    s.append(
        f'  <text x="58" y="464" fill="{AMBER}" font-size="9.6">'
        f'*v3.1.0 (f606d246): prefault() spawns all workers behind std::atomic&lt;bool&gt; go barrier + 64 MiB MADV_POPULATE_WRITE chunks (core/device/aql.cpp) — Track-4 pending.</text>'
    )
    return write_svg("prefill_512k_scaling.svg", s)


def chart_vram_host_budget_512k() -> Path:
    w, h = 1120, 520
    s = svg_header(
        w,
        h,
        "Qwen3.8-Flash-Next 512K Memory Placement Budget (113.32 GiB RAD2 IQR-V4)",
        "Dual R9700 (31.86 GiB/card, 28.35 GiB claimable) + NUMA-0 Host RAM | expert_tiered + YaRN-2x 512K (max-num-seqs: 2)",
    )

    bx0 = 46
    bw_total = 1028.0

    # --- Bar 1: Per-Card R9700 VRAM (31.86 GiB physical) ---
    s.append(f'  <text x="{bx0}" y="114" fill="{TEXT}" font-size="13.2" font-weight="700">1. Per-Card R9700 VRAM Allocation (31.86 GiB physical / 28.35 GiB claimable / 25.99 GiB elastic)</text>')
    vram_total = 31.86
    vram_segs = [
        ("VRAM Experts (base)", 18.41, GREEN, "18.41 GiB (71% elastic)"),
        ("QSA i8 KV (2x 512K)", 7.58, BLUE, "7.58 GiB"),
        ("Non-elastic*", 2.36, TEAL, "2.36 GiB"),
        ("Headroom / Driver", 3.51, GRAY, "3.51 GiB"),
    ]
    by1 = 128
    bh1 = 44
    cx = bx0
    for lbl, gib, col, inner in vram_segs:
        sw = (gib / vram_total) * bw_total
        s.append(f'  <rect x="{cx:.2f}" y="{by1}" width="{max(sw - 1.5, 2):.2f}" height="{bh1}" rx="4" fill="{col}" opacity="0.93"/>')
        tc = BG if col in (GREEN, TEAL, AMBER) else TEXT
        if sw >= 100:
            s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by1 + 19}" fill="{tc}" font-size="10.8" font-weight="700" text-anchor="middle">{html.escape(inner)}</text>')
            s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by1 + 34}" fill="{tc}" font-size="9.0" font-weight="600" text-anchor="middle">{html.escape(lbl)}</text>')
        elif sw >= 55:
            s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by1 + 19}" fill="{tc}" font-size="9.4" font-weight="700" text-anchor="middle">{html.escape(inner)}</text>')
            s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by1 + 34}" fill="{tc}" font-size="8.2" font-weight="600" text-anchor="middle">{html.escape(lbl)}</text>')
        cx += sw

    # Elastic lend indicator below bar 1
    exp_w = (18.41 / vram_total) * bw_total
    kv_w = (7.58 / vram_total) * bw_total
    s.append(f'  <line x1="{bx0}" y1="{by1 + bh1 + 8}" x2="{bx0 + exp_w + kv_w - 2:.1f}" y2="{by1 + bh1 + 8}" stroke="{AMBER}" stroke-width="1.3"/>')
    s.append(f'  <line x1="{bx0}" y1="{by1 + bh1 + 4}" x2="{bx0}" y2="{by1 + bh1 + 12}" stroke="{AMBER}" stroke-width="1.3"/>')
    s.append(f'  <line x1="{bx0 + exp_w + kv_w - 2:.1f}" y1="{by1 + bh1 + 4}" x2="{bx0 + exp_w + kv_w - 2:.1f}" y2="{by1 + bh1 + 12}" stroke="{AMBER}" stroke-width="1.3"/>')
    s.append(
        f'  <text x="{bx0 + (exp_w + kv_w) / 2:.1f}" y="{by1 + bh1 + 23}" fill="{AMBER}" font-size="9.8" font-weight="600" text-anchor="middle">'
        f'Elastic Pool 25.99 GiB/card — idle QSA i8 KV lends up to 7.36 GiB/card to routed experts</text>'
    )
    s.append(
        f'  <text x="{bx0 + bw_total}" y="{by1 + bh1 + 23}" fill="{MUTED}" font-size="9.2" text-anchor="end">'
        f'*incl. 220.78 MiB GDN f32 state + runtime</text>'
    )

    # --- Bar 2: Host RAM Active Pool & Caches (51.78 GiB allocated) ---
    s.append(f'  <text x="{bx0}" y="232" fill="{TEXT}" font-size="13.2" font-weight="700">2. Host RAM Active Tier &amp; Caches (51.78 GiB committed on 750 GiB DDR4, NUMA-0 2 MiB THP)</text>')
    host_total = 51.78
    host_segs = [
        ("Prefix Cache (569,624 entries)", 32.00, BLUE, "32.00 GiB — 569,624 entries (~2.28M tok)"),
        ("Active Host Pool (experts + dense)", 12.73, GREEN, "12.73 GiB"),
        ("Checkpoints (64 slots)", 7.05, PURPLE, "7.05 GiB"),
    ]
    by2 = 246
    bh2 = 44
    cx = bx0
    for lbl, gib, col, inner in host_segs:
        sw = (gib / host_total) * bw_total
        s.append(f'  <rect x="{cx:.2f}" y="{by2}" width="{max(sw - 1.5, 2):.2f}" height="{bh2}" rx="4" fill="{col}" opacity="0.93"/>')
        tc = BG if col in (GREEN, TEAL) else TEXT
        s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by2 + 19}" fill="{tc}" font-size="10.8" font-weight="700" text-anchor="middle">{html.escape(inner)}</text>')
        s.append(f'  <text x="{cx + sw / 2:.2f}" y="{by2 + 34}" fill="{tc}" font-size="9.0" font-weight="600" text-anchor="middle">{html.escape(lbl)}</text>')
        cx += sw

    # --- Ledger Summary Cards ---
    card_y, card_h, card_w = 314, 158, 502
    # Left Card: Dual R9700 GPU Ledger
    s.append(f'  <rect x="{bx0}" y="{card_y}" width="{card_w}" height="{card_h}" rx="8" fill="{BG}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'  <text x="{bx0 + 18}" y="{card_y + 24}" fill="{GREEN}" font-size="11.8" font-weight="700">GPU Tier Ledger (2x AMD Radeon AI PRO R9700, gfx1201)</text>')
    s.append(f'  <line x1="{bx0 + 16}" y1="{card_y + 33}" x2="{bx0 + card_w - 16}" y2="{card_y + 33}" stroke="{GRID}" stroke-width="1"/>')
    gpu_rows = [
        ("Claimable / Elastic VRAM", "28.35 GiB / 25.99 GiB per card"),
        ("vram_weights (rank 0)", "20.77 GiB (20.14 GiB tier, 47.68 GiB map)"),
        ("VRAM Routed Experts", "18.41 GiB/card base (+up to 7.36 GiB lent)"),
        ("QSA Paged KV Cache (i8)", "7.58 GiB/card = 1,048,604 tok (2x 512K)"),
        ("GDN Recurrent State (f32)", "220.78 MiB/card (exact f32)"),
    ]
    ry = card_y + 54
    for k, v in gpu_rows:
        s.append(f'  <text x="{bx0 + 18}" y="{ry}" fill="{MUTED}" font-size="10.0">{html.escape(k)}</text>')
        s.append(f'  <text x="{bx0 + card_w - 18}" y="{ry}" fill="{TEXT}" font-size="10.0" font-weight="700" text-anchor="end">{html.escape(v)}</text>')
        ry += 21

    # Right Card: Host RAM & Model Ledger
    rx = bx0 + card_w + 24
    s.append(f'  <rect x="{rx}" y="{card_y}" width="{card_w}" height="{card_h}" rx="8" fill="{BG}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'  <text x="{rx + 18}" y="{card_y + 24}" fill="{BLUE}" font-size="11.8" font-weight="700">Host RAM &amp; RAD2 Model Ledger (srv02, 750 GiB DDR4)</text>')
    s.append(f'  <line x1="{rx + 16}" y1="{card_y + 33}" x2="{rx + card_w - 16}" y2="{card_y + 33}" stroke="{GRID}" stroke-width="1"/>')
    host_rows = [
        ("RAD2 Container (IQR-V4)", "113.32 GiB (48L, 512E top-10 + 1 shared)"),
        ("Host RAM Active Pool", "12.73 GiB (1.43 fixed + 10.73-11.31 exp)"),
        ("Host Prefix Cache", "32.00 GiB (569,624 entries / ~4.35x 512K)"),
        ("Checkpoint Slots", "7.05 GiB (64 slots x 112.73 MiB)"),
        ("RAM-Offloaded Dense", "embedding + vision + ngram (NUMA-0 THP)"),
    ]
    ry = card_y + 54
    for k, v in host_rows:
        s.append(f'  <text x="{rx + 18}" y="{ry}" fill="{MUTED}" font-size="10.0">{html.escape(k)}</text>')
        s.append(f'  <text x="{rx + card_w - 18}" y="{ry}" fill="{TEXT}" font-size="10.0" font-weight="700" text-anchor="end">{html.escape(v)}</text>')
        ry += 21

    s.append(
        f'  <text x="{bx0}" y="492" fill="{MUTED}" font-size="9.6">'
        f'deploy/qwen38-radiance/radiance.yaml: tp: 2, tp-wire: exact, host-pool-mib: 65536, prefix-cache-mib: 32768, '
        f'checkpoint-slots: 64, rope-scaling: yarn:2 (524,288 ctx).</text>'
    )
    return write_svg("vram_host_budget_512k.svg", s)


def main() -> None:
    paths = [
        chart_decode_progression(),
        chart_prefill_512k_scaling(),
        chart_vram_host_budget_512k(),
    ]
    for p in paths:
        print(f"wrote & validated {p}")


if __name__ == "__main__":
    main()
