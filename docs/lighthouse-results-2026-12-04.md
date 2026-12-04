# Lighthouse — mesures réelles du 4 décembre 2026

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
