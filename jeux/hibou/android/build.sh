#!/usr/bin/env bash
# Fabrique JeuxDeHibou.apk à partir de ../index.html.
# Usage : ANDROID_HOME=/chemin/sdk KEYSTORE=hibou.jks ./build.sh
# Le SDK doit contenir "platforms;android-34" et "build-tools;35.0.0".
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:?ANDROID_HOME manquant}"
BT="$SDK/build-tools/${BUILD_TOOLS:-35.0.0}"; JAR="$SDK/platforms/android-34/android.jar"
KEYSTORE="${KEYSTORE:-hibou.jks}"; PASS="${KEY_PASS:-hibou-jeux}"
OUT=build; rm -rf "$OUT"; mkdir -p "$OUT"/{assets,res,gen,classes,dex}

# 1. le jeu, avec la police intégrée (fonctionne sans internet)
cp baloo2.woff2 "$OUT/assets/"
python3 - "$OUT/assets/index.html" <<'PY'
import re,sys
s=open('../index.html',encoding='utf-8').read()
s=re.sub(r'<link rel="preconnect"[^>]*>\n?','',s)
s=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>',
 '<style>@font-face{font-family:"Baloo 2";font-weight:400 800;font-display:swap;src:url(baloo2.woff2) format("woff2")}</style>',s)
assert 'fonts.googleapis' not in s
open(sys.argv[1],'w',encoding='utf-8').write(s)
PY

# 2. ressources, code, dex
"$BT/aapt2" compile --dir res -o "$OUT/res/res.zip"
"$BT/aapt2" link -I "$JAR" --manifest AndroidManifest.xml -A "$OUT/assets" \
  --min-sdk-version 21 --target-sdk-version 34 --version-code 2 --version-name 1.1 \
  --java "$OUT/gen" -o "$OUT/unsigned.apk" "$OUT/res/res.zip"
javac -nowarn -source 8 -target 8 -bootclasspath "$JAR" -d "$OUT/classes" \
  $(find src "$OUT/gen" -name '*.java') 2>&1 | grep -v 'warning' || true
"$BT/d8" --min-api 21 --lib "$JAR" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex" && zip -q ../unsigned.apk classes.dex)

# 3. alignement et signature
"$BT/zipalign" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -alias hibou -keyalg RSA -keysize 2048 \
  -validity 10000 -storepass "$PASS" -keypass "$PASS" -dname "CN=Jeux de Hibou" >/dev/null 2>&1
"$BT/apksigner" sign --ks "$KEYSTORE" --ks-pass "pass:$PASS" --out ../JeuxDeHibou.apk "$OUT/aligned.apk"
"$BT/apksigner" verify ../JeuxDeHibou.apk && ls -la ../JeuxDeHibou.apk
