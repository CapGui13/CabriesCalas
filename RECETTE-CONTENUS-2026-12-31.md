# Actualisation des contenus — 31 décembre 2026

- Accueil : tuile dédiée aux prochains tournois spéciaux du vendredi, notamment Chandeleur le 5 février 2027 ; même inventaire dans Vie du club. Dates passées, annulées, fermetures et absence de prochain rendez-vous traitées. Le calendrier régulier est conservé.
- Cours : initiation Chantal Boyé le mardi 10 h, perfectionnement mercredi 10 h ; jeu de la carte Guillaume Capron un lundi par mois à 9 h 45. Créneaux confirmés par GC, pas de cours de Sylvie. Les champs sont toujours éditables en administration.
- Documents : toutes les huit pages documentaires distinctes disponibles sur le site historique sont entièrement hébergées dans `docs/documents/`. Le texte de la zone documentaire (y compris les éventuelles erreurs du document d'origine) est reproduit à l'identique, sans le décor ou les éléments de navigation Publisher. Les liens ne dépendent plus de l'ancien site. Les liens de PV 2024 et 2025 de l'ancien index pointaient tous deux sur le PV 2025 ; pas de PV 2026 trouvé. Aucune version inventée. `tools/documents-manifest.json` atteste les SHA-256 source et texte de chaque page ; `tools/migrate-club-documents.py` reproduit la migration à partir des HTML sources collectés (Python/lxml).
- Tarifs et autres contenus inchangés. Préproduction, configuration du domaine et `noindex` conservés.

## Vérification

578 contrôles réussis : 118 modèle/API/qualité, 94 calendrier, 71 cours, 276 documents (48 ouvertures sur six écrans, empreinte du texte original et absence de requête distante), 19 serveur local. Aperçu privé vérifié visuellement ; pas de test sur iPhone physique.

Les recettes ciblées `tests/test-{specials,courses,documents}.cjs` utilisent Playwright Node (installer `playwright` et Chromium dans l'environnement de test), un serveur statique local sur 127.0.0.1:18796 servant `docs/`, et facultativement `CHROMIUM_PATH`.

Avant publication, la recette historique a également validé 187 configurations d'interface sans défilement interne ni erreur JavaScript ; le parcours d'administration GitHub simulé (édition, aperçu, publication, conflit, restauration, déconnexion) est réussi. Les titres des documents servent de liens directs pour conserver la page Club sans débordement à 1920 × 920 et 1440 × 900. Le bloc des AG est dépliable.
