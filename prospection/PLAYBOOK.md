# Agent de prospection Flamio : Instagram + TikTok

But : chaque jour, trouver des snacks et fast-foods indépendants actifs sur Instagram et TikTok, les qualifier, et préparer pour chacun un message privé personnalisé. **L'agent ne publie et n'envoie rien lui-même** : il produit une fiche d'envoi (`prospection/envois/AAAA-MM-JJ.md`) que Sam envoie à la main depuis le compte flamioapp.

Pourquoi à la main : Instagram et TikTok interdisent les messages automatisés (et leurs API officielles ne permettent pas d'écrire en premier à un compte inconnu). Un robot d'envoi fait bloquer le compte flamioapp, qui sert aussi aux vidéos. Envoyer 20 messages préparés prend environ 15 minutes.

Les règles de fond de `engine/PLAYBOOK.md` et `engine/REGLES_v2.md` s'appliquent aussi ici (vouvoiement, aucun chiffre inventé, tarifs, fonctions retirées, pas de concurrent nommé). `prospect.py check` en vérifie une partie automatiquement.

## Cible (qualification)
Un prospect est retenu seulement si TOUT est vrai :
- Commerce de restauration rapide **indépendant** en France : snack, kebab, tacos, burger/smash burger, pizzeria à emporter, chicken, bowl, crêperie. Pas de chaîne ni de franchise (liste `villes.json` > `exclure_chaines`, et tout compte qui mentionne « franchise », plusieurs dizaines d'adresses, etc.).
- Compte du **commerce lui-même** (pas un influenceur food, pas un média « bonnes adresses », pas un particulier).
- Ville identifiable (bio, adresse, code postal, hashtags).
- Actif : publication visible de moins de 2 mois si l'information est disponible.
- Pas déjà dans `prospects.json` (le script refuse les doublons ; un même commerce n'est contacté que sur UNE plateforme, de préférence celle où il publie le plus).

Score sur 10 (additionner) :
- +3 publie souvent (plusieurs posts/vidéos par mois) ;
- +2 entre 300 et 15 000 abonnés (assez établi pour avoir des habitués, assez petit pour lire ses messages) ;
- +2 met en avant ses clients, une communauté, des habitués, ou fait déjà des offres/jeux concours (sensible à la fidélisation) ;
- +1 mentionne carte de fidélité papier, « 10 achetés = 1 offert » ou équivalent (sujet direct) ;
- +1 adresse ou horaires clairs (vrai commerce physique) ;
- +1 nouvelle ouverture (moins d'un an : besoin de faire revenir les premiers clients).
Ne garder que les prospects **≥ 5**.

## Message privé (1er contact)
Format : 250 à 420 caractères, vouvoiement, 3 parties :
1. **Détail précis et vrai** vu sur le profil (un plat, une ouverture, une vidéo, le quartier). Jamais de compliment générique (« super compte ! »). Si on ne trouve rien de précis, écarter le prospect.
2. **Le problème en une phrase**, adapté au métier : clients de passage qui ne reviennent pas, carte papier perdue, semaine creuse, avis Google rares.
3. **Une question simple et fermée**, sans lien ni prix : « Vous avez déjà une carte de fidélité ? », « Ça vous intéresse que je vous montre en 2 minutes ? ».

Flamio est présenté en une demi-phrase maximum (carte de fidélité par QR code, sans appli pour les clients). Pas de lien dans le 1er message (les messages avec lien d'un compte inconnu finissent dans les « demandes » ou en spam). Signature : « Sam, Flamio ».

Exemples (à adapter, ne jamais copier tel quel) :
> Bonjour ! Je viens de voir votre vidéo du smash burger au cheddar fumé, ça donne faim 🔥 Question : vos clients du midi, vous arrivez à les faire revenir le soir ou le week-end ? Je travaille sur Flamio, une carte de fidélité par QR code (sans appli à télécharger pour vos clients). Vous avez déjà une carte de fidélité ? Sam, Flamio

> Bonjour, félicitations pour l'ouverture à la Guillotière ! Les premiers mois, le plus dur c'est que les clients de passage deviennent des habitués. On aide les snacks à ça avec une carte de fidélité par simple scan de QR code. Ça vous dirait que je vous montre en 2 minutes ? Sam, Flamio

Commentaire public (facultatif, Instagram surtout) : 1 phrase sincère sur la dernière publication, sans parler de Flamio, posté AVANT le message privé pour que le nom flamioapp soit déjà vu. Max 150 caractères.

## Relances et réponses
- Pas de réponse : relance 1 à J+3, relance 2 (dernière, avec flamioapp.fr) à J+7, puis statut `sans_reponse`. Les textes sont générés par `prospect.py fiche`.
- « Non », « pas intéressé », « stop » : statut `refus`, ne plus jamais écrire, remercier poliment.
- Réponse positive ou question : statut `repondu` ou `interesse`, répondre avec `MESSAGES.md` (objections). Le prix (30 € par mois, 1 mois d'essai offert, sans engagement) peut être donné **uniquement si le prospect le demande**. Objectif : qu'il démarre l'essai gratuit sur flamioapp.fr ou accepte une démo.
- Preuve sociale autorisée en réponse (pas dans le 1er message) : « Chez un snack pilote : 260 inscriptions en 2 semaines, dont 30 par parrainage. » Jamais présentée comme une garantie.

## Routine quotidienne (agent)
1. `cd prospection && python3 prospect.py ville` → ville du jour (la moins prospectée).
2. Recherche web (WebSearch, mode standard) : pour la ville et 4 à 5 métiers de `villes.json`, requêtes du type `snack <ville> instagram` avec `allowed_domains: ["instagram.com"]` et `kebab <ville> tiktok` avec `allowed_domains: ["tiktok.com"]`. Varier les métiers et les quartiers / codes postaux (ex. `tacos 69007`). Ne pas se connecter à Instagram ni TikTok, ne pas utiliser d'outil de scraping : uniquement les pages publiques et les résultats de recherche.
3. Qualifier et scorer chaque compte trouvé (section Cible). Objectif : 15 à 25 nouveaux prospects ≥ 5 par jour, répartis entre les deux plateformes. Ne retenir que ce qui est vérifiable : ne jamais inventer un plat, une date d'ouverture ou un nombre d'abonnés.
4. Pour chaque prospect retenu : écrire `--accroche` (le détail vu), `--message`, éventuellement `--commentaire`, puis `python3 prospect.py add ...`. Si le script dit NON CONFORME, réécrire le message (ne pas utiliser `--force`).
5. `python3 prospect.py fiche` → génère `envois/AAAA-MM-JJ.md` (nouveaux messages dans la limite de 20 Instagram / 15 TikTok par jour, relances dues, conversations à suivre).
6. Commit et push (`prospection: <ville>, N prospects`).
7. Compte rendu en 3 lignes : ville, nombre de prospects ajoutés par plateforme, chemin de la fiche du jour, et `prospect.py stats` résumé (taux de réponse).

Une fois par semaine (lundi) : lire `prospect.py stats` et les messages qui ont obtenu une réponse (`list --statut repondu` / `interesse`) ; noter dans `LEARNINGS.md` ce qui marche (métier, ville, plateforme, type d'accroche) et ajuster les messages de la semaine.

## Données et RGPD
Prospection B2B de commerces sur leurs comptes professionnels publics : seules les informations publiques du commerce sont stockées (nom, ville, compte, métier). Aucune donnée de particulier. Tout refus est respecté immédiatement et définitivement (statut `refus`).
