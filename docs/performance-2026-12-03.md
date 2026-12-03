# Fluidité du portfolio — 3 décembre 2026

## Contraintes

Conserver le design, les animations, les interactions et le démarrage automatique de la chambre 3D. Ne pas supprimer les médias ni les versions de secours.

## Changements

- Le moteur WebGL est créé uniquement pour une page contenant une scène `[data-gl]`. Expérience, Labo et Formation ne téléchargent plus les anciennes ressources 3D. Un retour animé à l’accueil initialise le moteur et réutilise le chargement déjà prêt.
- Après une sortie de l’accueil, les passes GPU du moteur principal sont suspendues tant qu’aucune scène n’est présente ; elles reprennent au retour.
- Sur l’accueil, cinq ressources de fond et de police suffisent au moteur principal. Le portrait et le casque hérités étaient déjà invisibles sous la chambre intégrée : ils gardent une interface inactive pour conserver le défilement et le compositeur, sans leurs modèles, textures ni matériaux coûteux. Les ressources d’origine restent dans le dépôt.
- La chambre utilise une représentation EXT_meshopt_compression sans filtre ni quantification. Les 570 blocs de géométrie décodés sont identiques aux originaux. Les maillages, matériaux, nœuds, textures, UV et animations sont conservés.
- Transport gzip de la géométrie : 10 591 545 → 9 057 537 octets (−14,5 %). Le décodeur MIT est hébergé avec le site ; il n’ajoute aucune connexion à un tiers.
- Si Meshopt ou le fichier récent est indisponible, le chargement revient à la version gzip précédente, puis aux fichiers glTF d’origine.
- Les chemins des médias de l’accueil sont absolus depuis la racine du site, puis préfixés par le constructeur GitHub Pages. Cela évite les requêtes vers /off-track/assets/ pendant un retour animé vers l’accueil.

## Vérification

`node tools/check-room-meshopt.mjs` compare les fichiers réellement écrits. `node tools/check-graphics-demand.cjs` vérifie l’absence de création GPU sur les pages sans scène, le partage du chargement, le retour vers l’accueil et les cinq ressources utiles. Les contrôles existants de démarrage, défilement, interactions Rive, fréquence de rendu, navigation et SEO sont également exécutés.

Reconstruction des fichiers Meshopt : `node tools/optimize-room-meshopt.mjs <dossier-du-paquet-meshoptimizer-1.3.0>`.

Les mesures avant/après publiées sont conservées dans le bilan livré dans la conversation. Les scores de performance sont des mesures de laboratoire ponctuelles, pas une garantie de Core Web Vitals pour tous les visiteurs.
