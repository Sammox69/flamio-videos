#!/bin/bash
# Fabrique JoueAvecFilou.apk sans Gradle.
# BT = dossier build-tools 35, PF = dossier android-34 (contient android.jar)
# CLE = fichier de signature .p12, CLE_MDP = son mot de passe. Garder la même clé pour les mises à jour.
set -euo pipefail
: "${BT:?}" "${PF:?}" "${CLE:?}" "${CLE_MDP:?}"
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/assets/polices" "$T/cls"
python3 page.py "$T/assets/index.html"
cp voix.js "$T/assets/"; cp polices/* "$T/assets/polices/"
"$BT/aapt2" compile --dir res -o "$T/res.zip"
"$BT/aapt2" link -I "$PF/android.jar" --manifest AndroidManifest.xml -A "$T/assets" -o "$T/a.apk" "$T/res.zip"
javac -Xlint:-options -encoding UTF-8 -source 8 -target 8 -bootclasspath "$PF/android.jar:$BT/core-lambda-stubs.jar" -d "$T/cls" $(find src -name '*.java')
"$BT/d8" --release --min-api 24 --lib "$PF/android.jar" --output "$T" $(find "$T/cls" -name '*.class')
(cd "$T" && zip -q a.apk classes.dex)
"$BT/zipalign" -f 4 "$T/a.apk" "$T/b.apk"
export CLE_MDP
"$BT/apksigner" sign --ks "$CLE" --ks-pass env:CLE_MDP --out ../JoueAvecFilou.apk "$T/b.apk"
rm -f ../JoueAvecFilou.apk.idsig
"$BT/apksigner" verify --verbose ../JoueAvecFilou.apk | head -5
