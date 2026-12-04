# Suivi historique et imports

État initial : les captures publiques et audits existent ; positions Google/Bing, citations IA et backlinks sont **non mesurés** (`null`). Le script ne fabrique pas une mesure en transformant l’ordre d’un outil de recherche en rang Google.

- `python tools/audit-seo.py --output reports/technical-audit.json` : neuf pages, métadonnées/Hn/sitemap/JSON-LD et empreinte de provenance.
- `node tools/check-seo.cjs` : intégrité des scripts et régression SEO.
- `python tools/capture-public-seo.py --competitors` : capture bornée de cinq sites (au plus trois pages/site), respect de robots.txt, sans cookie/compte/clé. Métadonnées, sujets et empreintes ; pas de republication des pages complètes.
- `python tools/seo_history.py data/history` : vérification des empreintes et du chaînage.
- `python tools/import-observations.py export.json --kind rankings` : import JSON validé, dédupliqué puis ajouté à l’historique ; types possibles `rankings`, `backlinks`, `ai-citations`.
- `python tools/seo-gaps.py observations-normalisees.json` : écarts à partir d’observations de périmètre commun uniquement.

Les imports ont une enveloppe `source_url`, `observed_at` (date ISO réelle), `records` ; champs requis dans `data/seo/monitoring.json`. Un export source doit être conservé localement avec son empreinte et son contexte. Pour Google Search Console/Bing, préciser que `position_metric` est une moyenne, la période, le pays et l’appareil effectivement filtrés. Ne pas inventer ces filtres si l’export ne les contient pas. Les exports concurrents doivent provenir du même fournisseur et périmètre avant calcul d’écarts. Un export sans ligne propre à Sofiane n’est pas assimilé à zéro : il faut une preuve de couverture, déclarée dans `owners_observed`, sinon le calcul est refusé.

Les données IA nécessitent le fichier de réponse réel : l’import calcule son empreinte. Conserver celui-ci dans un emplacement privé, sans clé, conversation confidentielle ou donnée de tiers ; le dépôt étant public, ne pas y ajouter automatiquement le texte intégral. Une URL citée peut être `null` : cela signifie « non observée dans cette réponse », pas « jamais citée ».

Chaque événement porte un identifiant unique, une date UTC de capture, la date d’observation si importée, l’empreinte de l’événement précédent et sa propre empreinte. L’écriture utilise un verrou et le mode création exclusive ; une modification ou rupture antérieure empêche l’ajout suivant. Une correction est un **nouvel événement** expliquant le précédent, sans le remplacer. Les captures initiales de documents Office sont conservées et marquées comme exclues de la comparaison.

La branche `seo-history` sera alimentée par la CI après intégration approuvée. Elle ne sert pas GitHub Pages. Les captures publiques supplémentaires et les exports restent des opérations explicites : aucune vérification payante ou appel de modèle IA n’est planifié. Les résultats Lighthouse sont synthétisés après chaque changement de `main`. Les scores bruts volumineux ont une rétention Actions de 90 jours, les synthèses dans Git n’expirent pas automatiquement.

Limite : append-only au niveau applicatif, avec historique Git ; ce n’est pas un stockage WORM empêchant un administrateur du dépôt de réécrire volontairement toutes les données et leurs empreintes. Ne pas modifier le préfixe d’historique déjà partagé entre `main` et `seo-history` : la CI doit échouer plutôt que réconcilier silencieusement des chaînes divergentes.

Après création de `seo-history`, effectuer les nouvelles captures et imports sur un checkout de cette branche, puis pousser cette branche seule. Ne pas ajouter des événements en parallèle dans `main` : une chaîne unique impose un ordre unique. La CI restaure la branche historique avant d’ajouter sa propre observation ; tout conflit de préfixe doit être examiné, jamais corrigé par écrasement ou push forcé.
