# Premier chargement de la chambre 3D

Le poster ancien avec sa rangée de liens était affiché avant la scène interactive et restait visible si un module ou un chargement échouait. Il ne correspond pas au rendu personnalisé actuel.

La vue intégrée démarre désormais avec un état de chargement discret, sans télécharger ni afficher ce poster. Le canevas est révélé après une première image réellement rendue. Le script de récupération est chargé avant les autres scripts de la chambre. Une erreur de démarrage relance automatiquement le document intégré, deux fois au maximum, sans rafraîchir la page du portfolio. Après ce budget, un bouton Réessayer reste disponible. Les erreurs tardives ordinaires n’interrompent pas une scène déjà prête. La perte du contexte WebGL déclenche une récupération.

La vapeur facultative ne bloque plus la disponibilité de la chambre. Les textures principales manquantes empêchent de déclarer la scène prête et passent par la récupération. Le modèle, les textures, le cadrage et les animations de la scène restent conservés.

Validation : `node tools/check-room-first-load.cjs`, contrôles existants de géométrie, curseur, interactions et SEO. Test réel en contexte de navigateur isolé, mobile 390×844, réseau Fast 4G et erreur injectée avant disponibilité : room-attempt=1, retour à ready automatique, poster et liens masqués, aucun téléchargement du poster. Une visite neuve normale passe également à ready.
