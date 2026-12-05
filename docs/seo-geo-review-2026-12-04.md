# Audit et plan SEO/GEO — 4 décembre 2026

Branche de revue : `review/seo-geo-quality-20261204`. Base : `94411fba4c52708d4b63061d3ea917d66fc85f7b`. Rien de cette branche n’est publié en production. La fusion et le déploiement restent soumis à l’accord du propriétaire.

## Résultat technique

| Contrôle | Constat et modification préparée |
|---|---|
| Canonical | Les neuf pages publiques ont une URL canonique absolue sous `https://sosocz.github.io/portfolio/`, identique à `og:url` et au nœud WebPage. |
| Sitemap | Six URL auparavant ; ajout des trois pages existantes ClipTw (présentation, conditions, confidentialité). Pas de `lastmod` inventé. |
| Robots | Fichier du projet conservé. Attention : les robots consultent `/robots.txt` à la racine du domaine, pas celui de `/portfolio/`. La racine publique répond 200, autorise l’exploration et annonce le bon sitemap (capture du 4 décembre). Aucun autre dépôt n’est modifié. |
| Meta | Titres et descriptions contrôlés, descriptions ClipTw désormais distinctes ; ajout des balises sociales absentes. |
| Hn | Un H1 par page publique, aucun saut de niveau détecté. Aucun titre ou texte du corps n’a été changé par l’enrichissement. |
| JSON-LD | Un graphe par page publique, Person/WebSite/WebPage ou types existants adaptés et fil d’Ariane. Ajout sur les mentions légales et les trois pages ClipTw. |
| Pages techniques | 404 et les deux documents de la chambre restent `noindex,follow`, hors sitemap. Le fragment `chambre-sxsx/content/panels.html` est un composant, pas une page éditoriale. |
| Scripts | Contrôle d’intégrité SRI sur source et export GitHub Pages. Le générateur signe les octets après réécriture de `/portfolio/`. |

Les données structurées reprennent uniquement l’identité et les contenus déjà publiés par le propriétaire. Le registre `data/seo/schema-sources.json` conserve l’URL, le fichier source, un extrait et l’empreinte du JSON-LD. Les citations de pages personnelles sont des sources déclaratives, pas une vérification par l’employeur ni une recommandation externe. Les affirmations de durée d’expérience et la liste de compétences répétées dans chaque graphe ont été retirées ; aucun diplôme, avis, note, salaire, audience ou approbation n’est ajouté. ClipTw est toujours décrit comme prototype sans intégration TikTok active.

Sources normatives : [Google, ProfilePage](https://developers.google.com/search/docs/appearance/structured-data/profile-page), [Schema.org WebPage](https://schema.org/WebPage), [sitemaps Google](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview), [robots.txt Google](https://developers.google.com/search/docs/crawling-indexing/robots/intro).

L’ancienne adresse ChatGPT Sites répond 200 et déclare la même URL canonique GitHub. Cette inspection du HTML ne démontre pas à elle seule une redirection exécutée par le navigateur ; aucun réglage de cette ancienne adresse n’a été modifié.

## Accessibilité et présentation

Les liens dans les paragraphes, listes et blocs de texte disposent d’un soulignement permanent, en plus de leur couleur. Le traitement des cartes, boutons et menus reste distinct. Le focus clavier existant est conservé. Les coordonnées de caméra, modèles, animations, CV et textes professionnels n’ont pas changé.

Cette correction correspond au [critère WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html). Elle ne permet pas, seule, de certifier la conformité WCAG de tout le site. Les autres corrections dépendront des résultats Lighthouse réels et de contrôles humains. Aucun ancien score n’est réutilisé comme mesure du jour.

## CI et seuils

`quality.yml` exécute les tests, les audits source/export et Lighthouse sur neuf pages, en mobile et ordinateur, à chaque push ou PR. Seuils bloquants : performance 80/100 ; accessibilité, SEO et bonnes pratiques 100/100. Un échec est visible et bloque le contrôle ; le seuil n’est pas diminué pour obtenir artificiellement du vert.

Lighthouse CI 0.16.1 utilise Lighthouse 13.6.0 via le verrou npm. Une exécution par page et appareil constitue une mesure de laboratoire, pas une moyenne terrain. Les assets sont servis localement depuis l’export réel ; les ressources HTTPS externes sont bloquées pour ne pas envoyer de données à des tiers. Le détail reste dans les rapports. La 3D automatique peut empêcher d’atteindre le seuil de performance sans arbitrage supplémentaire : aucun chargement à la demande ni changement visuel n’est imposé ici.

Les rapports sont conservés dans GitHub Actions (90 jours, nom unique par run/tentative), sans service de rapports public externe. Après intégration approuvée, un job sur `main` archive les mesures synthétiques dans une branche `seo-history` distincte de `gh-pages`. Il n’exécute pas de code de PR avec un jeton d’écriture, ne force pas de push et vérifie la chaîne d’empreintes avant ajout. Les rapports éphémères ne sont pas présentés comme une archive permanente. Aucun job de déploiement n’est ajouté.

## Cinq portfolios comparables en France

Sélection finale : Lyon pour Jâsir, EFREI Paris pour Aurélien, Reims pour Erwan Fonseca, Paris/Yvelines pour Louis, Toulouse pour Bastien, d’après leurs propres pages. Le profil Camara, exploré initialement, a été écarté faute de localisation française confirmable ; ses captures restent dans l’historique, hors panier actif.

Échantillon de profils SISR/infrastructure en début de parcours ; ce ne sont pas les cinq premiers résultats Google. La sélection porte sur leur spécialité et leur contenu public. Les pages ci-dessous sont pertinentes dans l’échantillon observé ; leurs meilleures performances en trafic, positions ou backlinks ne sont pas connues.

| Portfolio | Pages à étudier | Sujets constatés sur les pages publiques |
|---|---|---|
| [Jâsir Bounini-Ghourabi](https://portfolio.jasir.fr/) | [Projets personnels](https://portfolio.jasir.fr/projets-personnels.html), [projet professionnel](https://portfolio.jasir.fr/projet-professionnel.html) | Homelab, Proxmox, automatisation, CrowdSec, Prometheus/Grafana. |
| [Aurélien Gaborit](https://agaborit.fr/) | Accueil, sections « Synthèse E5 » et projets E6 | EFREI Paris ; infrastructure hybride, AD, Hyper-V, Proxmox, Prometheus/Grafana et documentation de missions. |
| [Fonseca](https://fonseca.alwaysdata.net/) | Accueil et ses liens documentaires | Windows/Linux, Active Directory, Zabbix, Proxmox et CrowdSec. Les fichiers Office ne sont pas assimilés à des pages HTML ni classés par trafic. |
| [Louis Deniel](https://portfoliolouisdeniel.com/) | Accueil, sections de projets et documentations | Active Directory, GLPI, Zabbix, RADIUS/802.1X, Wazuh et Snort. Les captures n’établissent pas les performances des documents liés. |
| [Bastien Boucaud](https://bastien-boucaud.fr/) | Accueil et catalogue de projets | VLAN, VPN site à site, Windows Server et formation SISR. Les deux pages de projets capturées sont peu textuelles : aucune supériorité éditoriale ou SEO n’est déduite. |

Des instantanés horodatés conservent les URL, statuts, empreintes et sujets observés, avec les erreurs éventuelles. Les premières captures qui avaient suivi des liens Office sont explicitement exclues de la comparaison. Les fichiers sources locaux sont conservés séparément ; le dépôt public ne republie pas le texte intégral des autres portfolios.

## Gaps : ce qui est établi et ce qui manque

Comparaison lexicale des neuf pages HTML du portfolio avec les pages publiques retenues : Proxmox, CrowdSec, Prometheus/Grafana, RADIUS/802.1X et Wazuh apparaissent chez certains pairs sans occurrence dans cet échantillon de pages HTML de Sofiane. Les PDF et dépôts liés ne sont pas inclus dans cette recherche de termes. Ce sont des **pistes de contenu**, pas des mots-clés positionnés ni des compétences à ajouter au CV. Ansible, Intune, Entra ID, PowerShell, Zabbix, GLPI et Active Directory sont déjà présents : il n’y a pas lieu de les présenter comme absents.

Les véritables Keyword Gaps restent `null` : aucun export de positions de périmètre commun n’a été fourni. Les Backlink Gaps restent `null` : aucun index de liens entrants commun n’est disponible. Les liens sortants d’un concurrent ne prouvent pas quels sites le citent. Aucune valeur n’est remplacée par zéro. `tools/seo-gaps.py` calcule les écarts sur des imports comparables (même moteur, pays, appareil, période, métrique et source ; même index pour les backlinks) et rappelle que l’absence dans un export partiel ne prouve pas l’absence sur le Web.

## Playbook priorisé avec les données disponibles

| Priorité | Action | Preuve / condition de validation | Coût externe |
|---|---|---|---|
| P0 | Relire cette branche, ses différences et les résultats CI avant toute intégration ou publication. | Neuf pages validées techniquement ; seuils Lighthouse visibles. | 0 $ |
| P0 | Préserver le résultat d’accessibilité obtenu et compléter les contrôles clavier humains. | Mesures du 5 décembre : 100/100 sur les neuf pages, mobile et ordinateur. Ce score ne certifie pas WCAG. | 0 $ |
| P0 | Profiler les tâches longues et le chargement initial avant d’optimiser davantage la 3D ; comparer les rendus et interactions. | Accueil mesuré à 27 mobile / 57 ordinateur ; seuil CI 80 non atteint. Ne pas modifier la caméra ou réduire la qualité sans revue. | 0 $ hors temps de développement |
| P1 | Après publication autorisée, vérifier sitemap et indexation dans Search Console et Bing Webmaster Tools. | Accès propriétaire non disponible ici ; ne pas créer de compte ni changer DNS en leur absence. Export gratuit réel pour amorcer le suivi. | 0 $ |
| P1 | Vérifier les informations de contact et mentions existantes ; ne pas créer une entreprise fictive. | Portfolio personnel, éditeur et hébergement déjà renseignés. Pas de SIRET ou d’adresse privée ajoutés. | 0 $ |
| P1 | Détailler les études de cas existantes AD/Intune/Zabbix : problème, architecture, étapes, résultat vérifiable, limites. | Travaux et captures personnels réels, anonymisés. Éviter la répétition du CV et du bloc supprimé. | 0 $ |
| P2 | Examiner un lab Proxmox, supervision ou Wazuh uniquement si Sofiane l’a réellement réalisé et peut le montrer. | Écart lexical observé chez les pairs ; aucune demande SEO chiffrée établie. | 0 $ hors temps personnel |
| P2 | Consolider les liens depuis les profils existants GitHub/LinkedIn et les projets réellement publiés. | Vérifier chaque page source et lien cible ; pas de campagne envoyée automatiquement. | 0 $ |
| P3 | Prioriser de nouveaux contenus ou liens selon exports de positions/backlinks et citations réelles. | Données manquantes : pas de liste de domaines à prospecter inventée ni d’achat de liens. | 0 $ par défaut |

Le suivi ne promet pas un rang Google/Bing, une mention par une IA ou un rich result. Les citations IA seront conservées avec prompt, modèle/version, date, pays, fichier de réponse et URL citée ; une absence dans une réponse n’est pas une absence générale.

## Vérification finale du 5 décembre

11 tests réussis, contrôle technique des neuf pages et intégrité des scripts validés, historique chaîné vérifié. Lighthouse atteint 100 en accessibilité/SEO/bonnes pratiques sur neuf pages, mobile et ordinateur. Le seuil de performance reste en échec ; détail et limites dans `lighthouse-results-2026-12-04.md`. Les exports Google/Bing, mesures de citations IA et données de liens entrants restent manquants. Leur suivi est prêt à recevoir des observations réelles ; aucun classement ou backlink n’est déduit des pages publiques.
