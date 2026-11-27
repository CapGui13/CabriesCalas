# Recette V11 — Bridge Club de Cabriès-Calas

Base : archive V10 GitHub fournie. Conservation du design, des contenus et de l’architecture GitHub Pages + API GitHub + JSON. Aucun dépôt créé ou modifié.

## Anomalies constatées et corrections

| Anomalie | Correction |
|---|---|
| Le test navigateur GitHub V10 ne testait que l'ouverture de la boîte de connexion malgré un compte-rendu plus ambitieux. | Parcours complet réellement automatisé, y compris erreur de jeton, aperçu, publication simulée, historique, restauration, conflit et déconnexion. |
| Le panneau GitHub affichait des indications propres au serveur local, et le libellé de connexion pouvait rester « Mot de passe ». | Texte contextualisé, libellé Jeton GitHub et indication de délai Pages. |
| Une session expirée pouvait nécessiter de fermer le panneau et de perdre le brouillon. | Bouton Reconnecter après échec d'enregistrement ; conservation des contenus et de la révision de référence. |
| Une session modifiée pendant la lecture préalable à l'écriture pouvait utiliser une autre identité pour le PUT. | Capture de l'identité et contrôle de génération avant envoi. Une écriture déjà envoyée n'est pas annulable par déconnexion. |
| Validation de date/heure par regex acceptant certaines valeurs non textuelles. | Vérification explicite des types. |
| Fichier distant excessivement volumineux et noms de dépôt . ou .. insuffisamment filtrés. | Rejet avant décodage et validation de configuration. |
| Import ou restauration asynchrone susceptible d'écraser un brouillon modifié entre-temps. | Vérification de génération du brouillon et de l'état du panneau avant application. |
| Ajout d'un tournoi avec dates de saison invalides susceptible de déclencher une exception. | Vérification préalable de la période et choix d'une date disponible dans le programme. |
| Initialisation du serveur local sur les constantes, ignorant un data.json déjà préparé. | Lecture du fichier JSON de contenus du projet au premier lancement. |
| Adresse et texte de contact des mentions légales statiques. | Synchronisation avec les contenus administrables. |
| Date courante du calendrier non réactualisée après minuit. | Mise à jour du repère de date lors du rafraîchissement de l'accueil. |
| CSP autorisant le JavaScript inline sans nécessité en production. | Retrait de unsafe-inline pour les scripts. Les styles inline demeurent autorisés pour la présentation. |
| Plusieurs tests responsive n'inspectaient pas le sous-onglet attendu. | Vérification explicite des 12 écrans/sous-écrans réels. |

## À vérifier avant publication

- [ ] Confirmer les tarifs, cours, thèmes, coordonnées et calendrier avec le bureau ; aucun XX € ni créneau fictif en production.
- [ ] Compléter les informations légales, la politique de confidentialité et l'hébergeur ; valider la diffusion publique des noms et des contenus historiques.
- [ ] Créer un dépôt dédié et vérifier son propriétaire, sa visibilité et les droits des collaborateurs. Ne jamais uploader .local, fichiers de secrets ni jetons.
- [ ] Renseigner owner et repo dans docs/config.js. Importer les contenus finaux dans docs/data.json.
- [ ] Configurer GitHub Pages sur main /docs et HTTPS. Vérifier les règles de branche et un jeton fine-grained limité au dépôt dédié, avec Contents lecture/écriture. La permission Contents n'est pas limitée à data.json.
- [ ] Exécuter un parcours réel depuis l'adresse Pages : consultation anonyme, connexion, aperçu, commit de test, affichage après déploiement, historique, restauration, conflit entre deux administrateurs, refus d'un jeton sans permission d'écriture. Ne pas confondre commit et déploiement réussi.
- [ ] Vérifier le rendu réel sur Chrome/Firefox/Safari, clavier, lecteur d'écran, zoom et mobile. Vérifier l'absence de blocage CSP sur le site hébergé.
- [ ] Conserver noindex tant que le club n'a pas validé la publication ; finaliser l'URL canonique et le visuel social absolu. Retirer noindex lors du lancement autorisé.
- [ ] Confirmer la maîtrise du nom de domaine et préparer les DNS, sans toucher à l'ancien site avant autorisation.

## Limites

Le navigateur de test ne peut pas accéder à localhost (ERR_BLOCKED_BY_ADMINISTRATOR). Les tests HTTP Node sont réels ; les tests Chromium injectent les sources et une API simulée, avec une politique script assouplie seulement pour l'injection. Aucun dépôt GitHub réel n'a été testé. Trois petites configurations utilisent encore le défilement interne. Les tests automatisés ne garantissent pas la sécurité ou l'accessibilité complète. La V11 est un candidat de mise en ligne, pas une recette de production signée.
