# Rock & Gems

Jeu de réflexion en 40 niveaux : ramasser toutes les gemmes de chaque mine. Les blocs de pierre sont incassables.

## Règles

- Flèches (ou W A S D) : déplacer le mineur. Il creuse la terre en passant.
- Les blocs de pierre sont incassables et la lave est infranchissable.
- Un rocher se pousse sur le côté s'il y a du vide derrière. Il tombe dès qu'il n'a plus d'appui.
- Un rocher qui tombe sur le mineur l'écrase.
- Un rocher poussé ou tombé dans la lave la bouche.
- U, Espace ou Retour arrière : annuler un coup. R : recommencer. Échap : liste des niveaux.
- Étoiles : 3 si le niveau est résolu en un nombre de coups égal ou inférieur à la meilleure solution possible.

## Fichiers

- `src/logic.js` : règles du jeu (partagées par le jeu et le générateur).
- `src/game.html` : interface et dessin.
- `tools/verify.js` : revérifie avec un second solveur que chaque niveau est faisable et que le nombre de coups enregistré est bien le minimum.
- `src/levels.json` : les 40 niveaux et le nombre de coups de la meilleure solution.
- `tools/levelgen.js` : génère les niveaux et vérifie chacun en explorant tous les états possibles
  (solvable, nombre minimal de coups, nombre de coups qui rendent le niveau impossible).
- `tools/build.js` : assemble `index.html` (version web) et `android/assets/index.html` (polices locales, hors ligne).
- `android/` : application Android (une WebView plein écran, format paysage).
- `dist/rock-and-gems.apk` : l'APK prêt à installer.

## Refaire l'APK

Prérequis : JDK 17+, Node, SDK Android avec `platforms;android-34` et `build-tools;34.0.0`
(variable `ANDROID_HOME`, par défaut `/opt/android`).

```
node tools/build.js
android/build_apk.sh
```

Le script crée une clé de signature `android/rockgems.keystore` si elle n'existe pas (elle n'est pas
versionnée). Pour qu'une nouvelle version s'installe par-dessus l'ancienne, il faut signer avec la même clé.

## Régénérer les niveaux

```
node tools/levelgen.js 2026 0 13 > a.json   # tranches à lancer en parallèle
```
puis fusionner les tranches dans `src/levels.json` (tableau de 40 objets `{rows, par}`).

## Compatibilité

Testé sur un émulateur Android 7.0 (moteur web Chrome 52, le plus ancien visé) : installation, plein écran
en paysage, commandes tactiles, victoire, sauvegarde de la progression, bouton Retour (menu puis sortie).
Le jeu évite les fonctions web récentes (grille CSS, `inset`, `roundRect`, couleurs à 8 chiffres) et
retombe sur les événements tactiles quand les « pointer events » manquent.
