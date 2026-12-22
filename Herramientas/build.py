#!/usr/bin/env python3
"""Arma el index.html único de NONE REMAIN (remake): three.js r128, el CSS y todos los scripts adentro.
Uso: python3 build.py <proyecto> <salida.html> [--three ruta/three.min.js] [--dev]  (--dev: deja three por fuera, para pruebas)"""
import sys, re, base64, os
proj, out = sys.argv[1], sys.argv[2]
three = '/home/claude/vendor/three128/package/build/three.min.js'
if '--three' in sys.argv: three = sys.argv[sys.argv.index('--three') + 1]
# scripts apartados (modo historia y supervivencia): no van en el index del remake
SKIP = set()
skipf = os.path.join(proj, 'tools_skip.txt')
if os.path.exists(skipf):
    SKIP = {l.strip() for l in open(skipf) if l.strip() and not l.startswith('#')}
html = open(os.path.join(proj, 'index.html'), encoding='utf-8').read()
css = open(os.path.join(proj, 'style.css'), encoding='utf-8').read()
def esc(js):
    return js.replace('</script', '<\\/script').replace('<!--', '<\\!--')
def asset(js):
    p = os.path.join(proj, 'src', 'devart.png')
    if 'src/devart.png' in js and os.path.exists(p):
        js = js.replace('src/devart.png', 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode())
    return js
# el CSS
html = re.sub(r'<link[^>]+href="style\.css"[^>]*>', lambda m: '<style>\n' + css + '\n</style>', html)
# three
t = open(three, encoding='utf-8').read()
html = re.sub(r'<script src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/r128/three\.min\.js"></script>', lambda m: '<script>' + esc(t) + '</script>', html)
# los scripts del juego
used, skipped = [], []
def rep(m):
    name = m.group(1)
    if name in SKIP or name[:-3] in SKIP:
        skipped.append(name); return ''
    js = open(os.path.join(proj, 'src', name), encoding='utf-8').read()
    used.append(name)
    return '<script>/* ' + name + ' */\n' + esc(asset(js)) + '\n</script>'
html = re.sub(r'<script src="src/([\w\-]+\.js)"></script>', rep, html)
assert 'src="src/' not in html, 'quedó un script sin meter'
open(out, 'w', encoding='utf-8').write(html)
print('ok', out, round(len(html.encode('utf-8')) / 1e6, 2), 'MB', len(used), 'scripts', ('· fuera: ' + ', '.join(skipped)) if skipped else '')
