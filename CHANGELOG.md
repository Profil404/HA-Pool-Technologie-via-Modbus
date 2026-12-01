## pool_technologie – Version à venir (numéro à définir par le mainteneur)

### ⚠️ À savoir avant la mise à jour
- **Identifiants des capteurs** : au premier démarrage, les identifiants internes des capteurs sont mis à jour (voir Correctifs). Les entités, leurs noms (`entity_id`) et leur historique ne changent pas. En revenant ensuite à une version antérieure, les capteurs seraient recréés en double (`sensor.…_ph_2`, l'ancien restant indisponible).

### ✨ Nouveautés
- **Production réelle (770)** : nouveau capteur, en lecture seule, de la production d'électrolyse réellement appliquée (%). Il suit la consigne en marche normale et baisse quand le volet est fermé, ce qui permet de faire son propre capteur « volet » (template) selon son installation. Il vaut 0 quand la cellule ne produit pas, et peut rester à 0 en régulation ORP automatique (observé sur un iBasel Duo). Activé sur Poolsquad UV et SERENE DUO, créé désactivé sur les autres modèles. Merci @cedricrosse et @chpego. (#13)
- **Modèle SERENE DUO** : nouveau choix dans l'assistant de configuration. Seules les entités confirmées sur ce modèle sont activées : pH, température, sel, taille du bassin, consigne pH et production réelle (lecture), concentration correcteur pH et mode boost. Les autres entités sont créées désactivées, à essayer ; l'heure d'inversion cellule (format différent sur ce modèle) et les ratios électrolyse et UV ne sont pas créés. Merci @boulaya66 et @chpego. (#15)

### 📘 Documentation
- **Marketplace** : l'intégration est rangée dans la catégorie Water > Pools & spas (`water.pools_spas`), et la section Installation du README n'est plus affichée dans la fiche du Marketplace (Home Assistant 2026.12 et plus), où elle faisait doublon. Merci @chpego.
- **Formulaire de contribution** : Racer et SERENE DUO ajoutés à la liste des modèles. Le README invite à tester toute entité marquée ❓, sans liste à tenir à jour.

### 🐛 Correctifs
- **Deux électrolyseurs** : avec un second électrolyseur configuré, aucun de ses capteurs n'était créé (« Platform pool_technologie does not generate unique IDs ») ; seuls ses réglages et interrupteurs l'étaient. Les identifiants des capteurs contiennent maintenant l'entrée de configuration, comme ceux des autres entités. Merci @chpego.
- **Température de l'eau et puissance cellule dans une autre unité** : en choisissant °F (ou kW) dans les réglages de l'entité, la valeur n'était pas convertie : 24,5 °C s'affichait « 24,5 °F ». Elle l'est maintenant. L'historique enregistré avant la mise à jour garde les anciennes valeurs. Merci @chpego.
- **Concentration correcteur pH avec un correcteur basique** : le registre 4208 contient aussi le type de correcteur (acide ou basique). Avec un correcteur basique, la concentration n'était pas lue, et la modifier depuis Home Assistant repassait le correcteur en acide sans le signaler. L'intégration lit maintenant la concentration seule et garde le type de correcteur à l'écriture ; si l'appareil ne répond pas à la relecture qui précède, rien n'est écrit. Rien ne change avec un correcteur acide. Merci @boulaya66 et @chpego. (#15)
- **Température en système impérial** : la température suit maintenant le système d'unités de Home Assistant, comme les autres intégrations. Une nouvelle installation en impérial l'affiche en °F ; une installation existante garde son unité actuelle, jusqu'à ce que vous choisissiez °F sur l'entité. Merci @chpego.

## pool_technologie – Version 261108

### ⚠️ À savoir avant la mise à jour
- **Heure inversion cellule** : cette entité n'est plus activée par défaut sur Poolsquad UV et Just Salt Pro. Sur certains électrolyseurs, l'appareil attend un autre format de valeur que celui envoyé par l'intégration : un réglage fait depuis Home Assistant pourrait être mal compris. **Ne modifiez pas ce réglage** tant que son fonctionnement n'est pas confirmé sur votre modèle. Si vous l'avez déjà, désactivez-la (les installations existantes la gardent). (#15)

### 🐛 Correctifs
- **Mode boost** : l'interrupteur affichait « activé » alors que le boost était en pause (minutes restantes gardées, drapeau retombé à 0). Il faut maintenant des minutes restantes (4188 > 0) **et** le drapeau levé (4182). Merci @boulaya66 et @chpego. (#15)
- **Intervalle de rafraîchissement** : à 0, l'électrolyseur n'était plus relu après la première lecture ; en négatif, il était interrogé en continu. Le minimum est maintenant de 1 seconde, et une valeur invalide déjà enregistrée est remplacée par 60 secondes, avec un avertissement dans le journal. Merci @chpego. (#18)

### 📘 Documentation
- **README** : « Heure inversion cellule » passe à ❓ dans le tableau de compatibilité (Poolsquad UV, Just Salt Pro), et @boulaya66 rejoint les crédits.

**Full Changelog**: https://github.com/Profil404/HA-Pool-Technologie-via-Modbus/compare/v261105...v261108

pool_technologie – Version 261105
	[Information] Home Assistant 2026.10.1 minimum requis
	[Amélioration] Connexion Modbus confiée à Home Assistant (async_get_unit) : l'intégration n'ouvre plus son propre client et ne dépend plus de pymodbus. Plus de threads ni de verrou : Home Assistant ne peut plus se figer quand l'électrolyseur est injoignable (#12, refonte par @chpego)
	[Amélioration] La connexion est partagée avec les autres intégrations Modbus qui utilisent la même passerelle, et rouverte automatiquement après une coupure (#7)
	[Amélioration] Démarrage de Home Assistant plus rapide quand l'électrolyseur est éteint : la première lecture se fait en arrière-plan (#12, merci @cedricrosse)
	[Amélioration] Redémarrage de Home Assistant électrolyseur éteint : les réglages (consignes, concentration, taille du bassin, heure d'inversion) et les interrupteurs (boost, régulation pH automatique) reprennent leur dernier état connu au lieu de leur valeur par défaut
	[Amélioration] Un registre utilisé par plusieurs entités (consigne pH, consigne ORP, taille du bassin) n'est plus lu qu'une seule fois par cycle
	[Amélioration] L'assistant de configuration vérifie que l'électrolyseur répond, refuse un électrolyseur déjà configuré (même adresse IP, port et adresse Modbus) et signale une passerelle déjà utilisée par Home Assistant avec d'autres paramètres de liaison
	[Amélioration] README : installation via le Marketplace intégré à Home Assistant depuis la 2026.11 (ex-HACS)
	[Information] Aucune migration : mêmes entités, mêmes identifiants, mêmes options. Pendant une coupure, les entités gardent leur dernière valeur et seul « État de la communication Modbus » passe à désactivé
	[Information] Testé sur Poolsquad UV (@cedricrosse) et sur Ibiza iBasel Duo (@Profil404) : démarrage, coupure, retour de l'électrolyseur et écritures

pool_technologie – Version 261102
	[Correctif] Home Assistant pouvait encore se figer au démarrage quand l'électrolyseur était injoignable : les entités de réglage et les interrupteurs ne font plus de lecture initiale tant que la connexion de départ n'a pas réussi, leur valeur est rafraîchie au premier cycle réussi (#12, merci @cedricrosse)

pool_technologie – Version 261029
	[Correctif] Home Assistant se figeait quand l'électrolyseur était injoignable (pompe arrêtée) : les cycles de lecture s'empilaient et saturaient les threads. Un seul cycle tourne désormais à la fois, le cycle est abandonné dès la première lecture en échec de connexion, et l'attente du verrou Modbus est limitée à 10 s (#12, merci @cedricrosse)

pool_technologie – Version 261024
	[Nouveauté] Poolsquad UV confirmé - Ratio électrolyse (2051) (#9, merci @pierrebaridon63)
	[Nouveauté] Poolsquad UV confirmé - Ratio UV (2050) (#9, merci @pierrebaridon63)
	[Amélioration] Poolsquad UV confirmé - Courant cellule (1062) (#8, merci @pierrebaridon63)
	[Amélioration] Poolsquad UV confirmé - Puissance cellule (1063) (#8, merci @pierrebaridon63)
	[Amélioration] Poolsquad UV confirmé - Réglage taille du bassin (4111) (#8, merci @pierrebaridon63)
	[Amélioration] Les entités confirmées sont créées et activées par défaut uniquement sur les nouvelles installations : les entités déjà présentes gardent leur état actuel (activables en un clic depuis la page de l'appareil)
	[Amélioration] 🎉 L'intégration est maintenant disponible dans le store officiel HACS : README mis à jour (badges, installation sans dépôt personnalisé)

pool_technologie – Version 261011
	[Nouveauté] Modèle Racer (sans sonde pH) disponible dans la liste de configuration (#4, merci @nadlio)
	[Nouveauté] Racer confirmé - Courant cellule (1062) (#4, merci @nadlio)
	[Nouveauté] Racer confirmé - Puissance cellule (1063) (#4, merci @nadlio)
	[Nouveauté] Concentration correcteur pH (4208) (#5, merci @Locodice67)
	[Nouveauté] Réglage taille du bassin (4111), confirmé sur Just Salt Pro (#5, merci @Locodice67)
	[Nouveauté] Poolsquad UV et Just Salt Pro confirmés - Heures de fonctionnement (4463) (#6, merci @Locodice67)
	[Nouveauté] Poolsquad UV et Just Salt Pro confirmés - Réglage heure d'inversion cellule (4170) (#6, merci @Locodice67)
	[Amélioration] Racer confirmé - Tension cellule (1061) (#4, merci @nadlio)
	[Amélioration] Racer confirmé - Consigne électrolyse (4168) (#4, merci @nadlio)
	[Amélioration] Les réglages éditables (consigne électrolyse, taille du bassin, heure d'inversion) suivent le même principe que les capteurs : non créés si confirmé non fonctionnel, créés mais désactivés par défaut si non testé, créés et activés si confirmé
	[Amélioration] README : tableau de compatibilité scindé en entités en lecture / entités en écriture, avec 3 notes de bas de page
	[Information] Les 4 alarmes cellule (registre 4172) ne sont pas intégrées pour l'instant : mapping des bits non confirmé (#4)

pool_technologie – Version 261001
	[Correctif] Entités indisponibles après une coupure de connexion de l'électrolyseur ou de la passerelle Modbus TCP (« Connection reset by peer ») : la connexion est maintenant refermée puis rouverte automatiquement, y compris pour les écritures (#7)
	[Nouveauté] Option « Régulation pH (sonde pH installée) », modifiable après coup : sans sonde pH, les entités pH ne sont pas créées, ce qui permet d'utiliser un électrolyseur sans pH comme le Racer (#4)
	[Amélioration] Les entités en lecture seule non confirmées sur un modèle sont créées mais désactivées par défaut (activables en un clic), pour les nouvelles installations uniquement. Concerne pour l'instant Tension cellule sur WaterAir Salt Gold Duo et Just Salt Pro
	[Amélioration] Nouveau format de version basé sur la date de publication (AAMMJJ) au lieu de 1.0.x

pool_technologie – Version 1.0.9
	[Correctif] Structure du dépôt corrigée pour HACS : fichiers de l'intégration déplacés dans custom_components/pool_technologie/ (retour de Frenck, mainteneur HACS)
	[Amélioration] Workflow hassfest.yml simplifié

pool_technologie – Version 1.0.8
	[Nouveauté] Modèle Just Salt Pro disponible
	[Nouveauté] Tension cellule (1061), non créée sur Ibiza iBasel Duo (registre à 0 en permanence sur ce modèle)
	[Nouveauté] Consigne électrolyse (4168), Poolsquad UV uniquement et sans sonde ORP (merci Pierre_Brdn)
	[Nouveauté] Traductions anglaise et espagnole
	[Amélioration] Consignes pH et ORP rafraîchies à chaque cycle : un changement fait depuis l'appli Pool Technologie est répercuté sans redémarrage
	[Amélioration] Détection de déconnexion plus fiable : une lecture isolée en échec n'est plus comptée à tort, et le seuil passe à 3 cycles ratés d'affilée
	[Amélioration] Attribut modbus_address exposé aussi sur les consignes et les interrupteurs
	[Amélioration] Template d'issue GitHub pour signaler un registre ou confirmer une entité, et tableau de compatibilité par modèle dans le README

pool_technologie – Version 1.0.7
	[Amélioration] Dépôt préparé pour HACS : hacs.json, LICENSE, logos, workflows de validation (HACS action + hassfest)
	[Correctif] manifest.json : champ issue_tracker ajouté et clés triées

pool_technologie – Version 1.0.6
	[Nouveauté] Interrupteur Régulation pH automatique
	[Nouveauté] Option sonde ORP, modifiable après coup : sans sonde, les entités ORP ne sont pas créées
	[Nouveauté] Intervalle de rafraîchissement configurable (au lieu de 60 s fixe)
	[Nouveauté] Modèles WaterAir Salt Gold Duo et Poolsquad UV disponibles
	[Nouveauté] Adresse Modbus en attribut de chaque capteur
	[Amélioration] Interrupteurs rafraîchis sur le même cycle que les capteurs, pour rester alignés sur l'intervalle configuré
	[Correctif] Mode boost : lecture Modbus tentée à chaque cycle même électrolyseur déconnecté, provoquant des avertissements de timeout
	[Correctif] Mode boost : sondage de reconnexion en double

pool_technologie – Version 1.0.5
	[Nouveauté] Interrupteur Mode boost
	[Amélioration] Lectures sautées quand l'électrolyseur est déconnecté, avec tentative de reconnexion périodique

pool_technologie – Version 1.0.4
	[Amélioration] Connexion Modbus TCP maintenue ouverte en continu
	[Amélioration] Lectures et écritures Modbus hors de la boucle principale de Home Assistant (plus de blocage de l'interface)
	[Amélioration] Un seul client Modbus partagé, avec verrou d'accès pour sérialiser les échanges
	[Amélioration] Relecture de confirmation après chaque écriture de consigne pH ou ORP
	[Amélioration] Lectures hors plage physique ignorées (pH, température, taux de sel, ORP)
	[Amélioration] Fermeture propre de la connexion au déchargement de l'intégration
	[Amélioration] Métadonnées iot_class / integration_type ajoutées au manifest
	[Amélioration] Entité de filtration supprimée (non utilisée)
	[Correctif] Le capteur binaire de communication Modbus ne reflétait pas l'état réel de la liaison
