"""Builds packaging/kbm/Bind-Editor.html: the offline bind editor shipped in the release.

    python packaging/kbm/bind-editor/build.py

editor.html is the page. This fills in the built-in 0.7.7 defaults (DEFAULT_BINDINGS_INI from
mnk.rs) and our bindings.ini (the "Custom" set), and writes one file with the key-cap icons
(icons/*.png, made by gen_icons.py) inside. The file needs no network and no install: double-click
it. Needs Pillow for the icon palette.
"""
import base64, io, json, os, re, sys
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
kbm = os.path.dirname(here)
repo = os.path.dirname(os.path.dirname(kbm))
rs = os.path.join(repo, 'crates', 'larp-hle', 'src', 'modules', 'gameinput', 'mnk.rs')


def default_ini():
    """DEFAULT_BINDINGS_INI: a Rust string literal that starts with a backslash-newline."""
    text = open(rs, encoding='utf-8').read()
    head = 'const DEFAULT_BINDINGS_INI: &str = "\\\n'
    start = text.index(head) + len(head)
    raw = text[start:text.index('";\n', start)]
    out, i = [], 0
    while i < len(raw):
        c = raw[i]
        if c != '\\':
            out.append(c); i += 1; continue
        n = raw[i + 1]
        if n == '\n':  # line continuation: skips the newline and the next line's indent
            i += 2
            while i < len(raw) and raw[i] in ' \t':
                i += 1
            continue
        out.append({'n': '\n', 't': '\t', '"': '"', '\\': '\\'}[n]); i += 2
    return ''.join(out).rstrip('\n')


page = open(os.path.join(here, 'editor.html'), encoding='utf-8').read()
my = open(os.path.join(kbm, 'bindings.ini'), encoding='utf-8-sig').read().rstrip('\n')
for tag, body in (('@@DEF@@', default_ini()), ('@@MY@@', my), ('@@STOCK@@', '')):
    assert '</script' not in body.lower()
    page = page.replace(tag, body)
page = page.replace('@@PROFILE@@', '077').replace('@@VER@@', '0.7.7')
assert '@@' not in page, re.findall(r'@@\w+@@', page)

icons = {}
folder = os.path.join(here, 'icons')
for name in sorted(os.listdir(folder)):
    if name.endswith('.png'):
        im = Image.open(os.path.join(folder, name)).convert('RGBA').quantize(colors=32, method=Image.Quantize.FASTOCTREE)
        buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
        icons[name[:-4]] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
marker = '<script>\n{\nconst PROFILE'
out = page.replace(marker, '<script>window.EMBED_ICONS=' + json.dumps(icons) + ';</script>\n' + marker, 1)
assert out != page
# offline: no web fonts, no host-app page description
out = re.sub(r'<link rel="(preconnect|stylesheet)"[^>]*fonts\.g[^>]*>\n?', '', out)
out = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', out)
assert 'fonts.g' not in out
dst = os.path.join(kbm, 'Bind-Editor.html')
open(dst, 'w', encoding='utf-8', newline='\n').write(out)
print('wrote %s (%d KB, %d icons)' % (dst, len(out) // 1024, len(icons)))
