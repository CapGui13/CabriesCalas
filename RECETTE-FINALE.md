# Recette finale — préparation au lancement

Le design public et les contenus existants sont conservés. Le site reste en préproduction (noindex).

## Contrôles techniques
- Performance : images publiques déjà différées lorsqu'elles sont secondaires, illustration principale WebP. Le test HTTP relève les tailles des images et les erreurs de chargement. Les variantes WebP sont générées depuis les originaux, conservés pour consultation et secours. Comparer les tailles et vérifier le rendu avant fusion.
- Accessibilité : navigation clavier, libellés, focus, zones tactiles et calendrier ; vérifier manuellement lecteur d'écran, contrastes et zoom à 200 %.
- Compatibilité : tests Chromium existants et smoke tests Chromium/Firefox/WebKit sur serveur HTTP, pas de certification Safari iOS physique.
- Administration : prévisualiser, enregistrer, exporter et restaurer. Le jeton GitHub doit être individuel, limité au seul dépôt et renouvelé selon la politique du club. Ne pas le transmettre. Préférer une session non mémorisée.
- Sécurité : CSP restrictive, requêtes API sans cache, contrôle de conflits, sauvegarde JSON et historique. La permission Contents Read and write couvre le dépôt entier, pas seulement data.json.
- SEO : métadonnées publiques préparées, indexation explicitement désactivée. Ne retirer noindex qu'après accord du bureau et choix de l'URL définitive. Ajouter alors URL canonique, sitemap et vérifier les résultats dans Search Console.
- PWA : manifeste, icônes existantes, raccourcis calendrier/contact, service worker limité au périmètre du club. En l'absence de réseau, page explicite sans calendrier périmé. Aucun jeton ni donnée administrateur ne sont mis en cache par ce service worker.
- Recette : vérifier liens internes, ressources, navigation mobile et erreurs JS via CI.

## À valider avec le bureau avant lancement officiel
- Tarifs 2026–2027, horaires de cours, programme, documents statutaires, coordonnées.
- Mentions légales, identité et accord du responsable de publication, hébergeur et confidentialité.
- Test réel de publication et restauration avec un jeton de test dûment autorisé.
- Test d'installation iPhone (Safari > Partager > Sur l'écran d'accueil) et Android (menu du navigateur > Installer ou Ajouter à l'écran d'accueil).
- URL officielle et autorisation avant changement DNS ou activation du référencement.
- Préserver l'ancien site jusqu'au feu vert.

## Sauvegarde
Exporter le JSON depuis Administration avant toute modification importante. Restaurer via Importer, prévisualiser, puis Enregistrer uniquement après vérification. La restauration génère une nouvelle révision.
