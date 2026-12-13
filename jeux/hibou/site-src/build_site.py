#!/usr/bin/env python3
"""Construit le site (dossier ../site) à partir du jeu ../index.html.
Usage : python3 site-src/build_site.py cards.json
cards.json contient {g1, g2, owl} : le HTML des cartes et du hibou, rendu par le jeu."""
import json, re, sys, os, shutil
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
site = os.path.join(root, 'site')
d = json.load(open(sys.argv[1], encoding='utf-8'))

DESC = {
 'compter': "Compter de 1 à 10 en touchant chaque objet.",
 'couleurs': "Reconnaître et nommer huit couleurs.",
 'formes': "Rond, carré, triangle, étoile, cœur, losange…",
 'lettres': "Reconnaître les lettres majuscules.",
 'comparer': "Trouver où il y en a le plus, ou le moins.",
 'suites': "Compléter une suite logique de formes.",
 'additions': "Additions jusqu'à 20, avec des objets à compter.",
 'soustractions': "Soustractions jusqu'à 20, les objets enlevés sont barrés.",
 'dix': "Les compléments à 10 avec une boîte de dix.",
 'dizaines': "Dizaines et unités, jusqu'à 99.",
}
def cards(h):
    def rep(m):
        g, style, icon, name = m.group(1), m.group(2), m.group(3), m.group(4)
        return f'<div class="gc" style="{style}"><span class="ic">{icon}</span><b>{name}</b><small>{DESC[g]}</small></div>'
    out = re.sub(r'<button class="gc" data-g="(\w+)" style="([^"]*)"><span class="ic">(.*?)</span>([^<]+)</button>', rep, h, flags=re.S)
    assert '<button' not in out
    return out

page = open(os.path.join(here, 'accueil.html'), encoding='utf-8').read()
page = page.replace('{{OWL}}', d['owl']).replace('{{G1}}', cards(d['g1'])).replace('{{G2}}', cards(d['g2']))
open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(page)

# le jeu, installable et hors ligne
g = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
g = re.sub(r'<link rel="preconnect"[^>]*>\n?', '', g)
g = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>',
 '<style>@font-face{font-family:"Baloo 2";font-weight:400 800;font-display:swap;src:url(/baloo2.woff2) format("woff2")}</style>\n'
 '<link rel="manifest" href="/manifest.webmanifest">\n<meta name="theme-color" content="#7cc8f2">\n'
 '<link rel="icon" href="/favicon-32.png">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
 '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
 '<meta name="apple-mobile-web-app-title" content="Hibou">', g)
g = g.replace('</body>', "<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{})</script>\n</body>")
assert 'fonts.googleapis' not in g
os.makedirs(os.path.join(site, 'jouer'), exist_ok=True)
open(os.path.join(site, 'jouer', 'index.html'), 'w', encoding='utf-8').write(g)

for f in ['manifest.webmanifest', 'sw.js', '_headers', 'netlify.toml']:
    shutil.copy(os.path.join(here, f), os.path.join(site, f))
print('site construit dans', site)
