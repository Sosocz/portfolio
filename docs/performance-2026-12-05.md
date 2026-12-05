# Optimisation sans changement de rendu — 5 décembre 2026

La chambre conserve ses modèles, textures, animations, caméra et lancement automatique. Aucun déploiement n’est effectué ; les changements sont commités dans la branche de revue.

## Passe transparente de l’ancien portrait

En mode chambre, les anciens objets tête/casque sont déjà inactifs. Pourtant le moteur effaçait et préparait encore une cible plein écran pour une scène vide à chaque image. Sa texture est constante et transparente. Elle est désormais initialisée une fois dans une cible 1×1 et réutilisée, sans modifier le shader qui la lit, les autres effets, la définition du canvas ou le rendu de la chambre. Le chemin historique/debug garde ses dimensions et sa passe complète.

La navigation libère aussi la cible `defaultRenderTarget` du portrait : seul `renderTarget` était libéré auparavant. Cela évite de conserver ce tampon GPU lors des allers-retours entre pages.

Source du comportement des cibles et de leur libération : [documentation Three.js](https://threejs.org/docs/pages/RenderTarget.html). L’optimisation porte sur une texture uniforme, pas sur une réduction de résolution des images visibles.

## Validation

`node tools/check-empty-room-pass.cjs` exerce les méthodes réelles : une initialisation pour 120 images, aucune rasterisation de la scène vide, aucun redimensionnement plein écran, chemin historique conservé et libération unique des tampons. Les contrôles existants de démarrage, navigation graphique, Rive, défilement et SRI sont conservés dans la CI.

Les scores de référence restent ceux du commit `956f61e` (accueil 27 mobile / 57 ordinateur). Le nouveau score doit être mesuré dans la CI ; aucun gain Lighthouse n’est annoncé avant cette mesure.

## Fond entièrement recouvert

Le compositeur dessine le fond général sous la couche opaque du décor de la chambre. Tant que cette dernière couvre exactement tout le viewport, cette passe de fond ne contribue à aucun pixel visible : elle est désormais exclue du dessin. Au premier déplacement, rétrécissement ou arrêt de la couche, le fond revient dans la même image. Les paramètres et horloges continuent d’être actualisés, donc l’animation reprend sans être figée ou décalée. Aucune suppression en mode historique/debug ; le test vérifie aussi les bandes découvertes de 0,01 pixel.

## Décodage de la géométrie hors du fil de rendu

Les blocs Meshopt sont désormais décodés dans un worker local, avec exactement le même décodeur et les mêmes octets. Un seul worker limite la concurrence sur les appareils modestes. Si le navigateur ne le permet pas, si son démarrage échoue ou si une opération expire, le décodage local historique reprend ; les fichiers originaux de secours sont conservés. Le worker est terminé en quittant le document.

`node tools/check-room-worker.mjs` compare les 570 blocs décodés dans un vrai thread avec la géométrie d’origine et teste l’absence de détachement des entrées ainsi que les replis après indisponibilité, erreur, arrêt et expiration. La caméra, les matériaux, textures, UV et animations restent identiques. [API Meshopt et décodage asynchrone](https://github.com/zeux/meshoptimizer/blob/master/js/README.md).

Les blocs prêts en même temps sont regroupés dans un transfert : le test des 570 blocs vérifie un seul envoi au worker, au lieu d’un message par bloc. Cela évite de multiplier les tâches de messages sur le fil d’affichage.
