"""Key-cap and mouse icons in the style of the project's own pictures
(white cap, thick black outline, black drop shadow, bold black label).
Design units: 52 = icon height. Output height = 52*OUT px."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

OUT = 2          # 104 px tall
SS = 4           # supersampling
K = OUT * SS     # units -> supersampled px
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
BLACK = (0, 0, 0, 255); WHITE = (255, 255, 255, 255); LIT = (62, 62, 62, 255)
dst = sys.argv[1]
os.makedirs(dst, exist_ok=True)

def font(size_units):
    return ImageFont.truetype(FONT, max(1, int(round(size_units * K))))

def canvas(w):
    im = Image.new('RGBA', (int(w * K), 52 * K), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def u(*v):
    return [x * K for x in v]

def cap(d, x0, y0, x1, y1, r=8, bw=3, fill=WHITE):
    """A cap whose outline box is (x0,y0)-(x1,y1); shadow down-right."""
    d.rounded_rectangle(u(x0 + 3, y0 + 4, x1 + 3, y1 + 4), radius=r * K, fill=BLACK)
    d.rounded_rectangle(u(x0, y0, x1, y1), radius=r * K, fill=fill, outline=BLACK, width=int(bw * K))

def finish(im, name):
    w, h = im.size
    im = im.resize((w // SS, h // SS), Image.LANCZOS)
    im.save(os.path.join(dst, name + '.png'))
    return im.size

def text_fit(d, label, box, size, minsize=8):
    x0, y0, x1, y1 = box
    while size > minsize:
        f = font(size)
        bb = d.textbbox((0, 0), label, font=f, anchor='ls')
        if bb[2] - bb[0] <= (x1 - x0) * K and (-bb[1]) <= (y1 - y0) * K:
            break
        size -= 0.5
    return font(size)

def draw_label(d, label, box, size):
    x0, y0, x1, y1 = box
    f = text_fit(d, label, box, size)
    cx = (x0 + x1) / 2 * K
    # Vertically center on cap height (letters with no descenders look centred).
    asc = -d.textbbox((0, 0), 'H', font=f, anchor='ls')[1]
    cy = (y0 + y1) / 2 * K + asc / 2
    d.text((cx, cy), label, font=f, fill=BLACK, anchor='ms')

# ---- small vector glyphs (unit coords, centred at cx, cy, size s) ----
def g_arrow(d, cx, cy, s, direction):
    """Filled arrow: triangle head + stem, pointing direction."""
    h = s; hw = s * 0.62; st = s * 0.2; head = s * 0.55
    pts_up = [(0, -h / 2), (hw, -h / 2 + head), (st, -h / 2 + head), (st, h / 2), (-st, h / 2), (-st, -h / 2 + head), (-hw, -h / 2 + head)]
    rot = {'up': lambda x, y: (x, y), 'down': lambda x, y: (x, -y), 'left': lambda x, y: (y, x), 'right': lambda x, y: (-y, x)}[direction]
    d.polygon([((cx + rot(x, y)[0]) * K, (cy + rot(x, y)[1]) * K) for x, y in pts_up], fill=BLACK)

def g_tri(d, cx, cy, s, direction, fill=BLACK, outline=None):
    a = s / 2
    p = {'up': [(0, -a), (a, a * 0.8), (-a, a * 0.8)], 'down': [(0, a), (a, -a * 0.8), (-a, -a * 0.8)],
         'left': [(-a, 0), (a * 0.8, -a), (a * 0.8, a)], 'right': [(a, 0), (-a * 0.8, -a), (-a * 0.8, a)]}[direction]
    d.polygon([((cx + x) * K, (cy + y) * K) for x, y in p], fill=fill, outline=outline, width=int(1.2 * K) if outline else 0)

def g_enter(d, cx, cy, s):
    w = s * 0.9; t = s * 0.17
    # vertical bar on right, horizontal to the left, arrow head at left
    d.rectangle(u(cx + w / 2 - t, cy - s / 2, cx + w / 2, cy + t / 2), fill=BLACK)
    d.rectangle(u(cx - w / 2 + s * 0.3, cy - t / 2, cx + w / 2, cy + t / 2), fill=BLACK)
    g_tri(d, cx - w / 2 + s * 0.2, cy, s * 0.55, 'left')

def g_tab(d, cx, cy, s):
    t = s * 0.17
    d.rectangle(u(cx - s / 2, cy - t / 2, cx + s * 0.15, cy + t / 2), fill=BLACK)
    g_tri(d, cx + s * 0.2, cy, s * 0.55, 'right')
    d.rectangle(u(cx + s * 0.42, cy - s * 0.38, cx + s * 0.42 + t, cy + s * 0.38), fill=BLACK)

def g_space(d, cx, cy, w, s):
    t = s * 0.16
    d.rectangle(u(cx - w / 2, cy + s * 0.25 - t, cx + w / 2, cy + s * 0.25), fill=BLACK)
    d.rectangle(u(cx - w / 2, cy - s * 0.15, cx - w / 2 + t, cy + s * 0.25), fill=BLACK)
    d.rectangle(u(cx + w / 2 - t, cy - s * 0.15, cx + w / 2, cy + s * 0.25), fill=BLACK)

ICONS = {}   # name -> {w, h, label for humans}

def key(name, label, w=52, size=30, glyph=None, two=None):
    im, d = canvas(w)
    x0, y0, x1, y1 = 3, 3, w - 4, 47
    cap(d, x0, y0, x1, y1)
    inner = (x0 + 6, y0 + 7, x1 - 6, y1 - 8)
    if two:  # two rows, e.g. Num / 7
        top, bot = two
        f1 = text_fit(d, top, (inner[0], 0, inner[2], 9), 11)
        d.text(((x0 + x1) / 2 * K, 19 * K), top, font=f1, fill=BLACK, anchor='ms')
        f2 = text_fit(d, bot, (inner[0], 0, inner[2], 17), 22)
        d.text(((x0 + x1) / 2 * K, 39 * K), bot, font=f2, fill=BLACK, anchor='ms')
    elif glyph:
        g, gs = glyph
        if label:
            # glyph left of the word
            f = text_fit(d, label, (0, 0, (x1 - x0) - 26, 16), size)
            tw = d.textlength(label, font=f) / K
            total = gs + 4 + tw
            gx = (x0 + x1) / 2 - total / 2 + gs / 2
            cy = (y0 + y1) / 2
            g(d, gx, cy, gs)
            asc = -d.textbbox((0, 0), 'H', font=f, anchor='ls')[1]
            d.text(((gx + gs / 2 + 4) * K, cy * K + asc / 2), label, font=f, fill=BLACK, anchor='ls')
        else:
            g(d, (x0 + x1) / 2, (y0 + y1) / 2, gs)
    else:
        draw_label(d, label, inner, size)
    ICONS[name] = {'w': w}
    return finish(im, name)

# ---- mouse ----
def mouse(name, lit=None, side=None, arrows=(), w=52):
    im, d = canvas(w)
    cx = w / 2 - (4 if arrows and set(arrows) <= {'up', 'down'} else 0)
    bx0, bx1, by0, by1 = cx - 15, cx + 15, 3, 47
    if {'left', 'right', 'n', 's'} & set(arrows):
        bx0, bx1, by0, by1 = cx - 12, cx + 12, 9, 42
    r = (bx1 - bx0) / 2
    split = by0 + (by1 - by0) * 0.40
    # shadow + body
    d.rounded_rectangle(u(bx0 + 3, by0 + 4, bx1 + 3, by1 + 4), radius=r * K, fill=BLACK)
    d.rounded_rectangle(u(bx0, by0, bx1, by1), radius=r * K, fill=WHITE, outline=BLACK, width=int(3 * K))
    # lit button: clip by drawing into a mask
    if lit in ('l', 'r'):
        mask = Image.new('L', im.size, 0); md = ImageDraw.Draw(mask)
        md.rounded_rectangle(u(bx0 + 3, by0 + 3, bx1 - 3, by1 - 3), radius=(r - 3) * K, fill=255)
        md.rectangle(u(0, split, w, 52), fill=0)
        if lit == 'l': md.rectangle(u(cx, 0, w, 52), fill=0)
        else: md.rectangle(u(0, 0, cx, 52), fill=0)
        im.paste(Image.new('RGBA', im.size, LIT), (0, 0), mask)
    d.line(u(bx0 + 1, split, bx1 - 1, split), fill=BLACK, width=int(2.4 * K))
    d.line(u(cx, by0 + 1, cx, split), fill=BLACK, width=int(2.4 * K))
    # wheel
    ww = 4 if 'left' not in arrows else 3.4
    wy0, wy1 = by0 + 5, split - 3
    if {'left', 'right', 'n', 's'} & set(arrows): wy0, wy1 = by0 + 4, split - 2
    d.rounded_rectangle(u(cx - ww, wy0, cx + ww, wy1), radius=ww * K, fill=LIT if lit == 'm' else WHITE, outline=BLACK, width=int(2.2 * K))
    if side:
        # two side buttons on the left, number on the body
        for i, yy in enumerate((split + 3, split + 9)):
            fillc = LIT if (side == '4' and i == 1) or (side == '5' and i == 0) else WHITE
            d.rectangle(u(bx0 - 7, yy, bx0 + 1, yy + 5.5), fill=fillc, outline=BLACK, width=int(1.6 * K))
        f = font(17)
        d.text((cx * K, (by1 - 6) * K), side, font=f, fill=BLACK, anchor='ms')
    for a in arrows:
        if a == 'up': g_tri(d, bx1 + 6.5, wy0 + 1, 9, 'up', WHITE, BLACK)
        if a == 'down': g_tri(d, bx1 + 6.5, wy1 + 3, 9, 'down', WHITE, BLACK)
        if a == 'n': g_tri(d, cx, 4.5, 8, 'up', WHITE, BLACK)
        if a == 's': g_tri(d, cx, 47.5, 8, 'down', WHITE, BLACK)
        if a == 'left': g_tri(d, bx0 - 6, (by0 + by1) / 2, 8, 'left', WHITE, BLACK)
        if a == 'right': g_tri(d, bx1 + 6, (by0 + by1) / 2, 8, 'right', WHITE, BLACK)
    ICONS[name] = {'w': w}
    return finish(im, name)

# ---- combos: small caps in a cluster ----
def mini(d, x, y, s, label, glyph=None):
    d.rounded_rectangle(u(x + 1.5, y + 2, x + s + 1.5, y + s + 2), radius=3 * K, fill=BLACK)
    d.rounded_rectangle(u(x, y, x + s, y + s), radius=3 * K, fill=WHITE, outline=BLACK, width=int(1.8 * K))
    if glyph:
        g_arrow(d, x + s / 2, y + s / 2, s * 0.55, glyph)
    else:
        f = font(s * 0.62)
        asc = -d.textbbox((0, 0), 'H', font=f, anchor='ls')[1]
        d.text(((x + s / 2) * K, (y + s / 2) * K + asc / 2), label, font=f, fill=BLACK, anchor='ms')

def combo(name, layout, w=52, s=15):
    """layout: list of (col,row,label,glyph) in a 3x2 grid or 1x2/2x1."""
    im, d = canvas(w)
    cols = max(c for c, *_ in layout) + 1; rows = max(r for _, r, *_ in layout) + 1
    gap = 1.5
    tw = cols * s + (cols - 1) * gap; th = rows * s + (rows - 1) * gap
    ox = (w - tw) / 2 - 1; oy = (52 - th) / 2 - 1
    for c, r, label, glyph in layout:
        mini(d, ox + c * (s + gap), oy + r * (s + gap), s, label, glyph)
    ICONS[name] = {'w': w}
    return finish(im, name)

# ================= the set =================
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789':
    key(ch, ch)
for n in range(1, 13):
    key(f'F{n}', f'F{n}', w=59, size=22)
key('Esc', 'Esc', w=67, size=22)
for name, lab in [('Grave', '`'), ('Minus', '-'), ('Equals', '='), ('LBracket', '['), ('RBracket', ']'), ('Backslash', '\\'),
                  ('Semicolon', ';'), ('Quote', "'"), ('Comma', ','), ('Period', '.'), ('Slash', '/')]:
    key(name, lab, size=30)
key('Backspace', 'Back', w=104, size=18, glyph=(lambda d, x, y, s: g_arrow(d, x, y, s, 'left'), 14))
key('Tab', 'Tab', w=88, size=18, glyph=(g_tab, 15))
key('CapsLock', 'Caps', w=104, size=18, glyph=(lambda d, x, y, s: g_arrow(d, x, y, s, 'up'), 14))
key('Enter', 'Enter', w=104, size=18, glyph=(g_enter, 15))
key('Shift', 'Shift', w=104, size=18, glyph=(lambda d, x, y, s: g_arrow(d, x, y, s, 'up'), 15))
key('LShift', 'L Shift', w=104, size=17)
key('RShift', 'R Shift', w=104, size=17)
key('Ctrl', 'Ctrl', w=88, size=19)
key('LCtrl', 'L Ctrl', w=88, size=17)
key('RCtrl', 'R Ctrl', w=88, size=17)
key('Alt', 'Alt', w=83, size=19)
key('LAlt', 'L Alt', w=83, size=17)
key('RAlt', 'R Alt', w=83, size=17)
key('LWin', 'Win', w=67, size=19)
key('RWin', 'R Win', w=83, size=17)
key('Apps', 'Menu', w=83, size=18)
def _space(d, x, y, s): g_space(d, x, y, 78, 30)
key('Space', '', w=135, glyph=(_space, 30))
key('PrtSc', 'PrtSc', w=83, size=17)
key('ScrLk', 'ScrLk', w=83, size=17)
key('Pause', 'Pause', w=83, size=17)
key('Insert', 'Ins', w=67, size=20)
key('Delete', 'Del', w=67, size=20)
key('Home', 'Home', w=83, size=18)
key('End', 'End', w=67, size=20)
key('PageUp', 'PgUp', w=83, size=18)
key('PageDown', 'PgDn', w=83, size=18)
for dname in ('Up', 'Down', 'Left', 'Right'):
    key(dname, '', glyph=(lambda d, x, y, s, dn=dname.lower(): g_arrow(d, x, y, s, dn), 22))
key('NumLock', '', w=59, two=('Num', 'Lk'))
for n in range(10):
    key(f'Num{n}', '', w=59, two=('Num', str(n)))
for name, lab in [('NumDiv', '/'), ('NumMul', '*'), ('NumSub', '-'), ('NumAdd', '+'), ('NumDecimal', '.')]:
    key(name, '', w=59, two=('Num', lab))
key('NumEnter', '', w=59, two=('Num', '\u21b5' if False else 'Ent'))
# mouse
mouse('Mouse1', lit='l')
mouse('Mouse2', lit='r')
mouse('Mouse3', lit='m')
mouse('Mouse4', side='4')
mouse('Mouse5', side='5')
mouse('WheelUp', lit='m', arrows=('up',), w=59)
mouse('WheelDown', lit='m', arrows=('down',), w=59)
mouse('Wheel', lit='m', arrows=('up', 'down'), w=59)
mouse('MouseMove', arrows=('n', 's', 'left', 'right'), w=59)
mouse('MouseLR', arrows=('left', 'right'), w=59)
mouse('MouseUD', arrows=('n', 's'))
# combos
combo('WASD', [(1, 0, 'W', None), (0, 1, 'A', None), (1, 1, 'S', None), (2, 1, 'D', None)], w=59)
combo('WS', [(0, 0, 'W', None), (0, 1, 'S', None)])
combo('AD', [(0, 0, 'A', None), (1, 0, 'D', None)])
combo('IJKL', [(1, 0, 'I', None), (0, 1, 'J', None), (1, 1, 'K', None), (2, 1, 'L', None)], w=59)
combo('Arrows', [(1, 0, '', 'up'), (0, 1, '', 'left'), (1, 1, '', 'down'), (2, 1, '', 'right')], w=59)
combo('ArrowsUD', [(0, 0, '', 'up'), (0, 1, '', 'down')])
combo('ArrowsLR', [(0, 0, '', 'left'), (1, 0, '', 'right')])
json.dump(ICONS, open(os.path.join(dst, 'index.json'), 'w'), indent=0)
print(len(ICONS), 'icons')
