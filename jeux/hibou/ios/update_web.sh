#!/usr/bin/env bash
# Recopie le jeu (../index.html) dans le projet iOS, avec la police intégrée (sans internet).
set -euo pipefail
cd "$(dirname "$0")"
W=JeuxDeHibou.swiftpm/Web
cp ../android/baloo2.woff2 "$W/"
python3 - "$W/index.html" <<'PY'
import re,sys
s=open('../index.html',encoding='utf-8').read()
s=re.sub(r'<link rel="preconnect"[^>]*>\n?','',s)
s=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>',
 '<style>@font-face{font-family:"Baloo 2";font-weight:400 800;font-display:swap;src:url(baloo2.woff2) format("woff2")}</style>',s)
assert 'fonts.googleapis' not in s
open(sys.argv[1],'w',encoding='utf-8').write(s)
PY
echo "Web/ à jour"
