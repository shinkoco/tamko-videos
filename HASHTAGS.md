# Hashtags et mots-clés Tamko — stratégie v2 (30/11/2026, fait foi)
Remplace l'ancienne liste vidIQ du 18/11 (TAGS, BROAD, YTAGS, GENTAGS de daily.py, désormais inutilisés). Sources : étude de Mathieu du 30/11 (mots-clés et hashtags TikTok et YouTube), recoupée avec vidIQ (30/11) et avec nos 19 formats. Le détail et les décisions sont aussi dans l'onglet ANALYSES du HUB.

## Principes
1. LES MOTS-CLÉS D'ABORD. TikTok lit la légende (surtout les 100 premiers caractères), le texte à l'écran et les paroles ; YouTube lit le titre et la description. Les hashtags renforcent ces mots, ils ne distribuent rien. Donc : la légende TikTok commence par le mot-clé du format (« Marble race : », « Ball escape challenge : »…) et le titre YouTube aussi, quand le titre ne le contient pas déjà. Jamais de bourrage ni de formule piège à clics.
2. LÉGENDES COURTES (option A, validée par Mathieu le 30/11) : 3 hashtags en TikTok et 3 en YouTube. Légende TikTok = mot-clé + phrase d'accroche + 3 hashtags, environ 95 à 135 caractères (TikTok n'affiche que les 2 premières lignes, ~100 caractères, avant « plus »). Description YouTube = mot-clé + phrase d'accroche + question + 3 hashtags, sans ligne de branding. YouTube n'affiche que les 3 premiers hashtags : la description en contient exactement 3, à la fin.
3. Jamais #shorts, #fyp, #foryou, #viral. Jamais un hashtag de la liste BLOCKED (#minigame, #lastonestanding, #lastmanstanding, #oddlysatisfying, #arcadegames, #bouncingballs, #balls, #ballz) : ils figurent dans notre liste de hashtags bloqués, même si l'étude de 30/11 en recommande deux.
4. RÈGLE (reprise de TELLR) : jamais deux hashtags avec le même mot ou la même famille de mots dans une publication (#minigames + #minigame, #simulationgame + #simulationgames, #survivalgames + #survivalchallenge, #whowillwin + #whowouldwin). Le script applique la règle.
5. PERTINENCE. Un hashtag ne va que sur les formats où il est vrai : pas de #ballrace sur un labyrinthe, pas de #physicsgames sur un test de vision. La liste par format est dans engine/hashtags.py (F), avec les noyaux interdits (nocore).
6. NICHE. Avec une chaîne de quelques abonnés, on vise des hashtags précis plutôt que #gaming ou #games. Repères HashtagRadar (cumulés, non officiels) : #minigames 124 000 publications, #simulation 219 700, #simulationgame 5 900, #simulationgames 2 900. Les autres hashtags n'ont pas de volume vérifié : ce sont des TESTS, pas des acquis.
7. Rien ne remplace le contenu : la distribution dépend d'abord du temps de visionnage (5,2 s en moyenne fin novembre), pas des hashtags.

## Mots-clés vérifiés avec vidIQ (30/11/2026, YouTube, recherches mensuelles estimées)
- marble race : ≈ 786 000, concurrence 60, demande en hausse (+40 %).
- ball race : ≈ 147 000, concurrence 39 (la meilleure cote).
- countries marble race : ≈ 73 000, concurrence 36 (colle à nos vidéos Pays).
- marble run race : ≈ 61 000, concurrence 47, +34 %.
- mini games : ≈ 351 000, concurrence 66 ; « mini games challenge » : moins de 750 (à ne pas utiliser comme expression).
vidIQ ne mesure que YouTube : pour TikTok, aucun volume de recherche n'est public.

## Comment ça marche (engine/hashtags.py, appelé par daily.py)
- Chaque format a : un mot-clé (kw), des hashtags du sujet précis (spec), des hashtags de famille (fam : course, survie, défi, simulation…) et les noyaux à éviter (nocore).
- Noyau (1 par publication, en rotation) : #minigames #simulationgames #physicsgames #gamechallenge #simulationgame.
- #whowillwin (étude) et #whowouldwin (utilisé jusqu'ici) alternent une vidéo sur deux : c'est un test A/B, jamais ensemble.
- TikTok = 1 spec + 1 fam (peut être #whowillwin / #whowouldwin) + 1 noyau ; en Noël, #christmas remplace le noyau. YouTube = 1 spec + 1 fam (jamais #who…) + 1 noyau. daily.py choisit, parmi les phrases d'accroche du format, une qui tient dans environ 125 caractères.
- La rotation suit le nombre de vidéos dans engine/history.json. Test rapide : `python3 engine/hashtags.py <format> [index]`.
- Les anciennes listes de daily.py ne servent plus. Ne pas modifier BLOCKED d'un seul côté : la copie de hashtags.py fait foi.

## Mesure (pour recentrer et percer dans la niche)
- Chaque vidéo garde ses hashtags : champ "hashtags" du manifest, "tags" dans engine/history.json, et la légende de la publication (Zernio analytics les renvoie avec le contenu).
- Bilan dans l'onglet ANALYSES du HUB chaque lundi : vues moyennes par hashtag, par noyau et par format. Conclure seulement à partir de 6 vidéos par hashtag. Retirer un hashtag qui a servi au moins 6 fois et reste sous 60 % de la moyenne générale ; le garder plus souvent au-dessus de 130 %. Écrire la décision (garder / retirer / tester). Jamais de chiffre inventé.
- On ne change rien d'autre en parallèle (court ~30 s sur TikTok, 3 créneaux, mise en page) pour que la mesure reste lisible.
