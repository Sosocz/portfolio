# Lighthouse — mesures réelles des 4–5 décembre 2026

Première passe sur le commit `4b5098a`, [run 47441328340](https://github.com/Sosocz/portfolio/actions/runs/47441328340). Lighthouse 13.6.0, une mesure par page/appareil, export local non compressé, ressources HTTPS externes bloquées. Ces scores ne sont pas ceux du site public en production ni des Core Web Vitals terrain.

| Page | Appareil | Performance | Accessibilité | SEO | Bonnes pratiques |
|---|---|---:|---:|---:|---:|
|  | desktop | 55 | 100 | 100 | 96 |
|  | mobile | 27 | 100 | 100 | 96 |
| calendar/ | desktop | 83 | 100 | 100 | 100 |
| calendar/ | mobile | 89 | 100 | 100 | 100 |
| cliptw-studio/ | desktop | 100 | 100 | 100 | 100 |
| cliptw-studio/ | mobile | 100 | 100 | 100 | 100 |
| cliptw-studio/conditions/ | desktop | 100 | 100 | 100 | 100 |
| cliptw-studio/conditions/ | mobile | 100 | 100 | 100 | 100 |
| cliptw-studio/confidentialite/ | desktop | 100 | 100 | 100 | 100 |
| cliptw-studio/confidentialite/ | mobile | 100 | 100 | 100 | 100 |
| mentions-legales/ | desktop | 100 | 100 | 100 | 100 |
| mentions-legales/ | mobile | 100 | 100 | 100 | 100 |
| off-track/ | desktop | 71 | 96 | 100 | 96 |
| off-track/ | mobile | 59 | 100 | 100 | 96 |
| on-track/ | desktop | 91 | 100 | 100 | 96 |
| on-track/ | mobile | 70 | 100 | 100 | 96 |
| projets/ | desktop | 100 | 100 | 100 | 100 |
| projets/ | mobile | 92 | 100 | 100 | 100 |

L’accueil charge environ 29,7 Mio dans cet environnement de test, dont la chambre et ses textures. Le chargement de la chambre apparaît encore en cours sur la capture finale du premier audit desktop ; cette passe ne valide donc pas les interactions et le rendu complet de la 3D. La caméra et les modèles sont inchangés. Le serveur local n’applique ni compression HTTP ni cache CDN : les opportunités de cache/compression ne doivent pas être attribuées telles quelles à GitHub Pages.

Les erreurs de console provenaient de candidats `srcset` encore dirigés vers `/assets/` plutôt que `/portfolio/assets/`. Le générateur a été corrigé et un test vérifie chaque candidat d’image responsive. L’échec de contraste concernait la date Société Générale sur fond sombre ; une correction ciblée est soumise à une seconde mesure. Aucun score n’a été supprimé ni remplacé par le résultat suivant.

## Seconde passe intermédiaire

Commit `e5a0c0c`, [run 47442637638](https://github.com/Sosocz/portfolio/actions/runs/47442637638) : bonnes pratiques et SEO à 100 sur les neuf pages en mobile et ordinateur après correction des chemins `srcset`. Accessibilité à 100 sur toutes les pages en ordinateur ; sur mobile, « Expérience » était encore à 96, la couleur claire devenant insuffisante sur le fond clair. La correction finale reprend le seuil responsive de 992 px utilisé par les animations de section existantes : gris foncé sur petit écran, gris clair sur panneau sombre en ordinateur. Les résultats intermédiaires sont conservés sans écrasement.

## Résultat final, 5 décembre 2026

Code proposé : `956f61ee812228cd191060bea532bf12460d691b`. [Mesures mobile](https://github.com/Sosocz/portfolio/actions/runs/47443941447), [mesures ordinateur de la PR](https://github.com/Sosocz/portfolio/actions/runs/47443948279), même version du code. Les neuf pages ont **100 en accessibilité, SEO et bonnes pratiques sur les deux appareils**. Les 11 tests et les audits techniques source/export réussissent. Les changements de présentation sont limités aux liens soulignés et à la lisibilité de la date ; le correctif des chemins rétablit les images attendues.

| Page | Performance mobile | Performance ordinateur | Accessibilité / SEO / bonnes pratiques (les deux) |
|---|---:|---:|---|
| Accueil | 27 | 57 | 100 / 100 / 100 |
| calendar/ | 56 | 96 | 100 / 100 / 100 |
| cliptw-studio/ | 100 | 100 | 100 / 100 / 100 |
| cliptw-studio/conditions/ | 100 | 100 | 100 / 100 / 100 |
| cliptw-studio/confidentialite/ | 100 | 100 | 100 / 100 / 100 |
| mentions-legales/ | 100 | 100 | 100 / 100 / 100 |
| off-track/ | 61 | 73 | 100 / 100 / 100 |
| on-track/ | 69 | 90 | 100 / 100 / 100 |
| projets/ | 92 | 100 | 100 / 100 / 100 |

**La CI reste en échec au seuil de performance 80.** Accueil : 27 mobile et 57 ordinateur. Expérience : 61/73 ; laboratoire : 69/90 ; formations : 56/96. Aucun seuil n’a été abaissé. Ces résultats de laboratoire varient entre exécutions, notamment avec la 3D et le serveur local ; ils ne constituent pas une mesure de trafic ou d’indexation.

Les mesures complètes et leurs empreintes sont synthétisées dans `reports/lighthouse-final-20261205.json` et les événements immuables de `data/history/`. Les derniers ajouts après le commit mesuré archivent les rapports et corrigent l’horodatage du générateur de provenance ; les fichiers du site testé restent identiques. Aucun déploiement n’a été effectué.
