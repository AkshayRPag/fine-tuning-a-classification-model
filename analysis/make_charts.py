"""Draws the README charts as plain SVG (no plotting library needed).
Inputs: portfolio_summary.json (from portfolio_analysis.py) plus the small result tables typed in below.
Usage: python make_charts.py   -> ../charts/*.svg"""
import json, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'charts')
os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(HERE, 'portfolio_summary.json')))
INK, MUTED, GRID, ACC, GREY, BLUE, DARK = '#2a2a33', '#6a6a75', '#ececf0', '#cd408f', '#c8e8a1', '#4c8f24', '#276419'   # d3 PiYG: pink = highlight, greens = the rest
FONT = 'font-family="Helvetica, Arial, sans-serif"'

def t(x, y, s, size=13, fill=INK, anchor='start', weight='normal'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{escape(str(s))}</text>'
def rect(x, y, w, h, fill, rx=2): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" fill="{fill}" rx="{rx}"/>'
def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + 1 > n and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur]
def subtitle(s): return ''.join(t(24, 56 + i * 16, line, 13, MUTED) for i, line in enumerate(wrap(s, 112)))
def note(y, s): return ''.join(t(24, y + i * 15, line, 11, MUTED) for i, line in enumerate(wrap(s, 120)))
def save(name, w, h, title, sub, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
           f'<rect width="{w}" height="{h}" fill="#ffffff" rx="8"/>' + t(24, 34, title, 18, weight='bold') + subtitle(sub) + body + '</svg>')
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(svg); print('wrote', name)

BANDS = ['1', '2-5', '6-20', '21+']; LAB = {'1': '1 listing', '2-5': '2-5 listings', '6-20': '6-20 listings', '21+': '21+ listings'}
B = S['bands']

# 1 and 7  two stacked columns joined by ribbons (share of hosts -> share of listings, share of listings -> share of reviews)
RC = {'1': '#c8e8a1', '2-5': '#7cb843', '6-20': ACC, '21+': DARK}
def ribbon(name, title, sub, ltitle, rtitle, lv, rv, foot):
    y0, H, xl, xr, cw = 120, 270, 250, 500, 36
    def stack(vals):
        y, out = y0, {}
        for b in BANDS: h = H * vals[b] / 100; out[b] = (y, y + h); y += h
        return out
    L, R = stack(lv), stack(rv)
    body = t(xl + cw / 2, 108, ltitle, 13, INK, 'middle', 'bold') + t(xr + cw / 2, 108, rtitle, 13, INK, 'middle', 'bold')
    for b in BANDS:
        (a0, a1), (b0, b1) = L[b], R[b]; mx = (xl + cw + xr) / 2
        body += (f'<path d="M{xl + cw},{a0:.1f} C{mx},{a0:.1f} {mx},{b0:.1f} {xr},{b0:.1f} L{xr},{b1:.1f} C{mx},{b1:.1f} {mx},{a1:.1f} {xl + cw},{a1:.1f} Z" '
                 f'fill="{RC[b]}" opacity="{0.75 if b == "6-20" else 0.45}"/>')
    for b in BANDS: body += rect(xl, L[b][0], cw, L[b][1] - L[b][0], RC[b], 0) + rect(xr, R[b][0], cw, R[b][1] - R[b][0], RC[b], 0)
    def labels(pos, vals, x, anchor, side):
        last = -99
        for b in BANDS:
            y = (pos[b][0] + pos[b][1]) / 2 + 4; y = max(y, last + 15); last = y; hot = b == '6-20'
            txt = f'{LAB[b]}  {vals[b]:.0f}%' if side == 'l' else f'{vals[b]:.0f}%  {LAB[b]}'
            body_add = t(x, y, txt, 13 if hot else 12, ACC if hot else INK, anchor, 'bold' if hot else 'normal')
            yield body_add
    body += ''.join(labels(L, lv, xl - 10, 'end', 'l')) + ''.join(labels(R, rv, xr + cw + 10, 'start', 'r'))
    body += note(y0 + H + 28, foot)
    save(name, 760, y0 + H + 80, title, sub, body)

ribbon('01_hosts_vs_listings.svg', 'Six percent of hosts run a quarter of the city',
       f'Inside Airbnb Chicago, snapshot 2026-09-19, {S["listings"]:,} listings; hosts grouped by how many listings they run',
       'Share of hosts', 'Share of listings', {b: B[b]['pct_hosts'] for b in BANDS}, {b: B[b]['pct_listings'] for b in BANDS},
       'Each ribbon follows one group of hosts from its share of hosts to its share of listings. The 6-20 group grows from 6% of hosts to 25% of listings.')

# 2  who supplies each price band
rows = list(S['price_mix'].items()); cols = {'1': '#c8e8a1', '2-5': '#7cb843', '6-20': ACC, '21+': DARK}
body = ''; x0, W = 150, 540
for k, b in enumerate(BANDS): body += rect(150 + k * 125, 74, 12, 12, cols[b]) + t(168 + k * 125, 85, LAB[b], 12, MUTED)
for i, (pb, d) in enumerate(rows):
    y = 108 + i * 56; body += t(x0 - 12, y + 19, pb, 13, INK, 'end') + t(x0 - 12, y + 35, f'{d["listings"]:,} listings', 11, MUTED, 'end'); x = x0
    for b in BANDS:
        v = d['share_by_band'][b]; w = W * v / 100
        body += rect(x, y, w, 28, cols[b], 0)
        if w > 34: body += t(x + w / 2, y + 19, f'{v:.0f}%', 12, '#ffffff' if b in ('6-20', '21+') else INK, 'middle', 'bold' if b == '6-20' else 'normal')
        x += w
save('02_price_mix_by_host_group.svg', 760, 350, 'The cheapest listings belong to mid-size hosts',
     'Share of listings in each price band, by host portfolio size. 6-20 hosts supply 41% of listings under $100', body)

# 3  rating by host group
body = t(24, 86, 'Mean overall rating', 13, INK, weight='bold') + t(400, 86, 'Listings rated below 4.5', 13, INK, weight='bold')
lo, hi, xa, xb = 4.60, 4.90, 150, 340
for v in (4.6, 4.7, 4.8, 4.9):
    x = xa + (v - lo) / (hi - lo) * (xb - xa); body += f'<line x1="{x:.1f}" y1="100" x2="{x:.1f}" y2="270" stroke="{GRID}"/>' + t(x, 288, f'{v:.1f}', 11, MUTED, 'middle')
for i, b in enumerate(BANDS):
    y = 125 + i * 40; hot = b == '6-20'; m = B[b]['mean_rating']; x = xa + (m - lo) / (hi - lo) * (xb - xa); pc = B[b]['pct_rating_below_4_5']
    body += t(xa - 12, y + 5, LAB[b], 13, ACC if hot else INK, 'end', 'bold' if hot else 'normal')
    body += f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="{ACC if hot else BLUE}"/>' + t(x + 12, y + 5, f'{m:.2f}', 12)
    body += rect(400, y - 10, pc * 13, 20, ACC if hot else GREY) + t(400 + pc * 13 + 6, y + 5, f'{pc:.1f}%', 12)
body += note(318, 'The left axis starts at 4.60, so read the gaps, not the heights. 6-20 vs everyone else: -0.078 points (95% bootstrap interval -0.100 to -0.059). 6-20 vs 21+ is a tie (-0.012, interval -0.043 to +0.020). The gap to single-listing hosts also holds inside the $100-299 band and for listings with 10+ reviews.')
save('03_rating_by_host_group.svg', 760, 400, 'Mid-size hosts get the lowest guest ratings',
     f'Overall review rating by host portfolio size ({sum(B[b]["rated"] for b in BANDS):,} rated listings)', body)

# 4 and 5  before / after dumbbells (sealed test set of 102 reviews)
def dumbbell(name, title, sub, before_lab, after_lab, rows, foot):
    lo, hi, xa, xb = 40, 100, 340, 640
    X = lambda v: xa + (v - lo) / (hi - lo) * (xb - xa)
    body = f'<circle cx="30" cy="84" r="7" fill="{BLUE}"/>' + t(44, 88, before_lab, 12, MUTED) + f'<circle cx="300" cy="84" r="7" fill="{ACC}"/>' + t(314, 88, after_lab, 12, MUTED)
    body += t(722, 112, 'Change', 12, MUTED, 'middle')
    for v in range(lo, 101, 10):
        body += f'<line x1="{X(v):.1f}" y1="122" x2="{X(v):.1f}" y2="{122 + len(rows) * 44}" stroke="{GRID}"/>' + t(X(v), 138 + len(rows) * 44, f'{v}%', 11, MUTED, 'middle')
    for i, (lab, a, b) in enumerate(sorted(rows, key=lambda r: r[1] - r[2])):
        y = 144 + i * 44
        body += t(xa - 70, y + 2, lab, 13, INK, 'end') + t(xa - 70, y + 17, DESC[lab], 10, MUTED, 'end')
        body += f'<defs><linearGradient id="g{name[:2]}{i}" gradientUnits="userSpaceOnUse" x1="{X(a):.1f}" x2="{X(b):.1f}" y1="0" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{ACC}"/></linearGradient></defs>'
        body += f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="url(#g{name[:2]}{i})" stroke-width="4"/>'
        body += f'<circle cx="{X(a):.1f}" cy="{y}" r="8" fill="{BLUE}"/><circle cx="{X(b):.1f}" cy="{y}" r="8" fill="{ACC}"/>'
        body += t(X(a) - 14, y + 4, f'{a}%', 12, MUTED, 'end') + t(X(b) + 14, y + 4, f'{b}%', 12, INK, 'start', 'bold')
        body += t(722, y + 5, f'+{b - a}', 14, INK, 'middle', 'bold')
    body += note(160 + len(rows) * 44, foot)
    save(name, 760, 230 + len(rows) * 44, title, sub, body)

FIELDS = {  # field: (prompted Llama with worked examples, fine-tune v1, fine-tune v2), % correct on the sealed test reviews
    'Primary topic': (44, 73, 82), 'Review type': (73, 86, 89), 'Priority': (60, 77, 84),
    'Can the host fix it?': (64, 87, 93), 'Resolved or not': (75, 93, 96), 'How the host reacted': (81, 92, 94)}
DESC = {'Primary topic': 'the main cause: repair, noise, cleanliness, ...', 'Review type': 'complaint, warning, tip, suggestion or praise',
        'Priority': 'how serious the problem is: high, medium, low', 'Can the host fix it?': 'could the host fix it, or is it out of their hands',
        'Resolved or not': 'ongoing, under consideration, resolved, unresolved', 'How the host reacted': 'attended, responsive, ignored or misled'}
dumbbell('04_gain_over_prompted_llama.svg', 'Fine-tuning beat prompting on every field',
         'Accuracy on 102 sealed test reviews: Llama 3.1 8B with worked examples in the prompt vs fine-tune v2',
         'prompted Llama, no training', 'fine-tune v2',
         [(k, v[0], v[2]) for k, v in FIELDS.items()],
         'Axis starts at 40%. Test reviews were never used in training or as prompt examples. Fine-tune v2 gave valid output for 101 of the 102 and is scored on those.')

# 6  loss by epoch
body = ''; xa, xb, ya, yb = 110, 620, 110, 330
lo, hi = 0.10, 0.30
Y = lambda v: yb - (v - lo) / (hi - lo) * (yb - ya)
for v in (0.10, 0.15, 0.20, 0.25, 0.30): body += f'<line x1="{xa}" y1="{Y(v):.1f}" x2="{xb}" y2="{Y(v):.1f}" stroke="{GRID}"/>' + t(xa - 8, Y(v) + 4, f'{v:.2f}', 11, MUTED, 'end')
X = {1: 220, 2: 510}
for series, col in [('training loss', GREY), ('validation loss', ACC)]:
    vals = {'training loss': (0.2708, 0.1719), 'validation loss': (0.2656, 0.2513)}[series]
    pts = ' '.join(f'{X[e]},{Y(v):.1f}' for e, v in zip((1, 2), vals))
    body += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/>'
    other = {'training loss': (0.2656, 0.2513), 'validation loss': (0.2708, 0.1719)}[series]
    for e, v, o in zip((1, 2), vals, other): body += f'<circle cx="{X[e]}" cy="{Y(v):.1f}" r="6" fill="{col}"/>' + t(X[e], Y(v) + (-12 if v > o else 22), f'{v:.3f}', 12, INK, 'middle', 'bold')
body += t(X[1], 356, 'end of epoch 1', 12, INK, 'middle') + t(X[2], 356, 'end of epoch 2', 12, INK, 'middle')
body += rect(130, 78, 12, 12, GREY) + t(148, 89, 'training', 12, MUTED) + rect(230, 78, 12, 12, ACC) + t(248, 89, 'validation', 12, MUTED)
body += note(388, 'Loss is measured on the answer tokens only. Validation kept falling in epoch 2, so the epoch-2 checkpoint was kept. Only epoch-end values were logged.')
save('06_loss_by_epoch.svg', 760, 430, 'The model kept learning in the second epoch',
     'QLoRA fine-tune of Llama 3.1 8B Instruct, 890 training and 96 validation reviews, one free Kaggle T4', body)
