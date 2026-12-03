"""Generate the in-banner typing animation (pure SVG/SMIL) and splice it into banner.svg."""
import re
import sys

LINES = [
    "Full-stack software engineer",
    "Probably building software...",
    "...& chasing good food",
    "5+ years building web & cloud apps",
]
FONT_SIZE = 26
CW = 15.6          # forced width per character (textLength keeps it exact on every font)
CX, Y = 600, 205   # centre x, baseline y
TYPE, ERASE, HOLD, GAP = 0.07, 0.03, 1.6, 0.35
COLOR = "#e0688f"

# Build a global timeline of (time, active line, chars shown).
steps, t = [], 0.0
for i, line in enumerate(LINES):
    n = len(line)
    for k in range(n + 1):
        steps.append((t, i, k)); t += TYPE
    t += HOLD - TYPE
    for k in range(n - 1, -1, -1):
        steps.append((t, i, k)); t += ERASE
    t += GAP
TOTAL = t

def fmt(x):
    return f"{x:.4f}".rstrip("0").rstrip(".")

key_times = ";".join(fmt(s[0] / TOTAL) for s in steps)

def x0(i):
    return CX - len(LINES[i]) * CW / 2

out = []
for i, line in enumerate(LINES):
    widths = ";".join(fmt(k * CW if li == i else 0) for _, li, k in steps)
    text = line.replace("&", "&amp;")
    out.append(
        f'    <clipPath id="type{i}"><rect x="{fmt(x0(i))}" y="{Y - 32}" height="44" width="0">'
        f'<animate attributeName="width" dur="{fmt(TOTAL)}s" repeatCount="indefinite" calcMode="discrete" '
        f'keyTimes="{key_times}" values="{widths}"/></rect></clipPath>'
    )
    out.append(
        f'    <text clip-path="url(#type{i})" x="{fmt(x0(i))}" y="{Y}" textLength="{fmt(len(line) * CW)}" '
        f'lengthAdjust="spacingAndGlyphs">{text}</text>'
    )

cursor_x = ";".join(fmt(x0(li) + k * CW + 2) for _, li, k in steps)
out.append(
    f'    <rect y="{Y - 24}" width="3" height="30" rx="1.5" fill="{COLOR}">'
    f'<animate attributeName="x" dur="{fmt(TOTAL)}s" repeatCount="indefinite" calcMode="discrete" '
    f'keyTimes="{key_times}" values="{cursor_x}"/>'
    f'<animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>'
)

block = (
    f'  <g font-family="\'SF Mono\', Menlo, Consolas, \'Liberation Mono\', monospace" '
    f'font-size="{FONT_SIZE}" font-weight="500" fill="{COLOR}">\n'
    + "\n".join(out)
    + "\n  </g>"
)

path = sys.argv[1]
svg = open(path, encoding="utf-8").read()
svg = re.sub(r"  <!-- typing:start -->.*?<!-- typing:end -->",
             lambda _: "  <!-- typing:start -->\n" + block + "\n    <!-- typing:end -->",
             svg, flags=re.S)
open(path, "w", encoding="utf-8").write(svg)
print(f"cycle {TOTAL:.2f}s, {len(steps)} steps")
