# Applications Android Flamio

Un seul projet, deux applications :

| Variante | Nom sur le téléphone | Identifiant | Ouvre |
|---|---|---|---|
| `client` | Flamio | fr.flamioapp.client | `CLIENT_URL` |
| `restaurant` | Flamio Pro | fr.flamioapp.restaurant | `RESTAURANT_URL` |

Les adresses se changent en haut de `app/build.gradle`.

Chaque application ouvre le site Flamio en plein écran. Elle gère la caméra (scan de QR code), l'envoi de fichiers, le bouton retour et un écran « Pas de connexion ». Les liens externes (téléphone, WhatsApp, Google Maps, avis Google) s'ouvrent dans l'application du téléphone.

## Compiler

Prérequis : JDK 17+ et le SDK Android (platform 35).

1. `local.properties` : `sdk.dir=/chemin/vers/android-sdk`
2. `keystore.properties` (jamais dans git) : `storeFile`, `storePassword`, `keyAlias`, `keyPassword`
3. `./gradlew assembleRelease`

Sorties : `app/build/outputs/apk/client/release/` et `app/build/outputs/apk/restaurant/release/`.

Pour une mise à jour, augmenter `versionCode` et signer avec la même clé.
