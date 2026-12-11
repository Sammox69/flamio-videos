#!/usr/bin/env bash
# Compile l'APK de Rock & Gems sans Gradle : aapt2 + javac + d8 + apksigner.
# Prérequis : ANDROID_HOME avec platforms;android-34 et build-tools;34.0.0, JDK 17+.
set -euo pipefail
cd "$(dirname "$0")"
SDK=${ANDROID_HOME:-/opt/android}
BT=$SDK/build-tools/34.0.0
JAR=$SDK/platforms/android-34/android.jar
OUT=build
rm -rf $OUT && mkdir -p $OUT/res $OUT/gen $OUT/classes $OUT/dex
node ../tools/build.js
$BT/aapt2 compile --dir res -o $OUT/res/res.zip
$BT/aapt2 link -o $OUT/base.apk -I $JAR --manifest AndroidManifest.xml -A assets \
  --java $OUT/gen --min-sdk-version 21 --target-sdk-version 34 \
  --version-code ${VERSION_CODE:-2} --version-name ${VERSION_NAME:-2.0} $OUT/res/res.zip
javac --release 11 -nowarn -classpath $JAR -d $OUT/classes $(find src $OUT/gen -name '*.java')
$BT/d8 --release --min-api 21 --lib $JAR --output $OUT/dex $(find $OUT/classes -name '*.class')
cp $OUT/base.apk $OUT/unsigned.apk
(cd $OUT/dex && zip -q -j ../unsigned.apk classes.dex)
$BT/zipalign -f -p 4 $OUT/unsigned.apk $OUT/aligned.apk
KS=${KEYSTORE:-rockgems.keystore}
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias rockgems -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass rockgems -keypass rockgems -dname "CN=Rock and Gems" >/dev/null 2>&1
fi
mkdir -p ../dist
$BT/apksigner sign --v4-signing-enabled false --ks "$KS" --ks-pass pass:rockgems --key-pass pass:rockgems --out ../dist/rock-and-gems.apk $OUT/aligned.apk
$BT/apksigner verify ../dist/rock-and-gems.apk && echo "APK : $(cd ../dist && pwd)/rock-and-gems.apk"
