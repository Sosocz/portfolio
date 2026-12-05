# Fournisseurs et contrôle des coûts

Comparaison de documentation publique officielle, consultée le 4 décembre 2026. **Aucun compte créé, abonnement activé, essai avec carte bancaire, recharge ni appel d’API SEO payante. Dépense externe : 0 $.** Les prix d’accès ci-dessous ne sont pas des devis pour une requête. Pays couverts, profondeur historique, nombre de lignes, devise et fiscalité doivent être revérifiés avant toute sélection.

| Fournisseur | Usage possible | Accès/coût public vérifié | Décision actuelle |
|---|---|---|---|
| [DataForSEO](https://dataforseo.com/pricing) | SERP Google/Bing, recherche de mots-clés, liens, données de visibilité IA selon endpoint | Paiement à l’usage, sans abonnement ; recharge minimale 50 $. Tarif effectif dépend de l’API, du mode et des paramètres. | Désactivé : recharge incompatible avec budget 0 $. |
| [Moz](https://moz.com/products/api/pricing) | Données de liens et métriques selon produit | Page officielle inaccessible lors de cette vérification ; prix, quota gratuit et conditions de carte non confirmés. Des copies sur domaines tiers ne sont pas utilisées. | Désactivé : ne pas inventer de tarif ni transmettre une clé à un miroir. |
| [Majestic](https://majestic.com/plans-pricing) | Index de backlinks et historique de liens | Full API affiché à 379,99 €/mois ; tarif annuel distinct. Lite/Pro ne donnent pas le même accès API complet. | Désactivé : abonnement inutile pour cette phase gratuite. |
| [SE Ranking](https://seranking.com/api.html) | Domaines, mots-clés, backlinks, suivi selon les API | API indépendante à l’usage affichée à partir de 45 €/250 000 crédits. Coût par opération à vérifier sur la grille dédiée. | Désactivé : aucun paquet de crédits acheté. |
| [Serpstat](https://serpstat.com/page/pricing-plans/) | Recherche SEO, backlinks, suivi et visibilité IA selon formule | API annoncée avec Team et Agency. La page affiche différentes périodes de facturation : aucun montant n’est repris comme devis d’appel. | Désactivé : pas d’essai, de carte ni d’abonnement. |
| [SpyFu](https://developer.spyfu.com/docs/api-pricing) | Données SEO concurrentielles et pages selon couverture du service | API liée à Pro + AI/Team et facturée selon les lignes retournées et l’endpoint ; crédit mensuel inclus annoncé. | Désactivé : engagement et facturation mensuelle non autorisés. Couverture FR à confirmer avant achat. |

Choix actuel : **captures publiques gratuites et imports de données réelles**, sans fournisseur payant privilégié. Search Console/Bing Webmaster Tools peuvent fournir gratuitement les données du site si le propriétaire donne les exports ; leurs moyennes de position ne doivent pas être comparées à des rangs SERP instantanés.

## Architecture et activation future

`tools/seo_providers.py` expose un registre de fournisseurs, un contrat `read()` et un cache immuable. Seul `manual-json` est branché. Les autres noms et `paid_request()` échouent **avant** de lire des identifiants ou d’effectuer une requête réseau. Il n’existe donc aucune dépense cachée ni mécanisme automatique de recharge. Les adaptateurs facturants ne sont pas implémentés/testés : leur future activation nécessitera une revue.

Avant **chaque** future requête payante, présenter au propriétaire : fournisseur et domaine officiel vérifié, endpoint exact, paramètres normalisés, période, quantité maximale, prix unitaire et URL/date de la grille, devise, coût estimé et plafond total taxes comprises si applicable. Si le prix est inconnu, refuser. Attendre une autorisation explicite portant sur cette requête et ce plafond ; une autorisation globale ou passée ne vaut pas autorisation pour la suivante. Vérifier le cache avant la demande. Aucune nouvelle tentative automatique après résultat réseau incertain : vérifier d’abord la facturation.

Ne lire une clé qu’après cette approbation et vérification de l’hôte HTTPS, sans redirection inter-domaines ; ne jamais la mettre dans des URL, logs, rapports ou commits. Ne jamais l’envoyer à un fournisseur de recherche, un miroir de documentation ou un outil de scraping. La CI n’utilise aucun secret de fournisseur SEO.

Le cache distingue fournisseur, requête normalisée et période d’observation. Une même donnée ne déclenche aucun nouvel appel. Un changement de période est une nouvelle observation, à faire approuver à nouveau si elle coûte de l’argent. Les champs `api_key`, `token`, `password`, etc. sont refusés à l’import : cela ne constitue pas un détecteur universel de secrets ; les exports doivent être relus et expurgés avant import.
