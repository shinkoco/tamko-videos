#!/usr/bin/env python3
"""Hashtags et mots-clés Tamko, stratégie v2 du 30/11/2026 (voir HASHTAGS.md, fait foi).

Usage module : from hashtags import pick, keyword
Usage CLI    : python3 hashtags.py <format> [index]
Sortie : 3 hashtags TikTok + 3 hashtags YouTube déjà contrôlés (interdits, famille de mots), et le mot-clé du format.
Règles : jamais #shorts/#fyp/#viral, jamais un hashtag de BLOCKED (retirés par TikTok), jamais deux hashtags
de la même famille de mots dans une publication, pertinence au format (pas de #ballrace sur un labyrinthe).
"""
import json, re, sys

BANNED = {"#shorts", "#short", "#fyp", "#foryou", "#foryoupage", "#viral", "#pourtoi"}
# Hashtags que TikTok a déjà retirés / limités pour Tamko (hérités de daily.py) : ne jamais les remettre.
BLOCKED = {"#bouncingballs", "#balls", "#ballz", "#minigame", "#arcadegames", "#lastonestanding",
           "#lastmanstanding", "#oddlysatisfying"}

# Famille de mots : deux hashtags qui contiennent le même radical sont interdits ensemble.
STEMS = ["minigame", "simulation", "survival", "physics", "marble", "race", "racing", "escape", "challenge",
         "whow", "satisfying", "ballgame", "countr", "domino", "battle", "elimination", "guess", "music",
         "maze", "plinko", "meteor", "space", "rocket", "duck", "vision", "eye", "glass", "press",
         "rock", "territory", "chain", "bouncing", "arcade", "game"]
SAME = {"racing": "race", "escape": "escape", "whow": "who"}


def families(tag):
    t = tag.lower().lstrip("#")
    out = set()
    for s in STEMS:
        if s in t:
            out.add(SAME.get(s, s))
    # "game" seul est trop générique (simulationgame, mazegame) : on ne le garde que s'il n'y a rien d'autre
    if len(out) > 1:
        out.discard("game")
    return out or {t}


# Hashtags "noyau" (toute la chaîne, ce sont des mini-jeux de simulation) : 1 par publication, en rotation.
# Repères HashtagRadar (étude du 30/11) : #minigames 124 k publications, #simulation 219,7 k,
# #simulationgame 5,9 k, #simulationgames 2,9 k. Les autres n'ont pas de volume vérifié : ce sont des tests.
CORES = ["#minigames", "#simulationgames", "#physicsgames", "#gamechallenge", "#simulationgame"]

# Par format : kw = mot-clé principal (début de la légende TikTok et du titre YouTube),
# spec = hashtags du sujet précis, fam = hashtags de la famille (course, survie, défi, simulation...),
# nocore = noyaux hors sujet pour ce format. #whowillwin est alterné avec #whowouldwin (test A/B).
F = {
 "dup":       {"kw": "Ball physics game", "spec": ["#ballgames", "#bouncingball", "#ballsimulation"], "fam": ["#physicsgames", "#satisfyingsimulation"]},
 "grow":      {"kw": "Satisfying ball simulation", "spec": ["#bouncingball", "#ballgames"], "fam": ["#satisfyingsimulation", "#physicsgames"]},
 "press":     {"kw": "Glass break challenge", "spec": ["#hydraulicpress", "#glassbreak"], "fam": ["#physicsgames", "#satisfyingvideo"]},
 "battle":    {"kw": "Country battle simulation", "spec": ["#countryballs", "#countrybattle"], "fam": ["#eliminationgame", "#survivalgames", "#whowillwin"], "nocore": ["#physicsgames"]},
 "survival":  {"kw": "Survival game", "spec": ["#survivalgames", "#survivalchallenge"], "fam": ["#eliminationgame", "#battleroyale", "#whowillwin"], "nocore": ["#physicsgames"]},
 "meteors":   {"kw": "Meteor survival game", "spec": ["#meteorshower", "#survivalgames", "#dodgechallenge"], "fam": ["#battleroyale", "#whowillwin"], "nocore": ["#physicsgames"]},
 "race":      {"kw": "Marble race", "spec": ["#marblerace", "#ballrace"], "fam": ["#racingchallenge", "#whowillwin"], "nocore": []},
 "ducks":     {"kw": "Duck race", "spec": ["#duckrace", "#rubberduck", "#cuteanimation"], "fam": ["#racingchallenge", "#whowillwin"], "nocore": ["#physicsgames"]},
 "rings":     {"kw": "Ball escape challenge", "spec": ["#ballescape", "#spinningrings"], "fam": ["#ballgames", "#willitescape"], "nocore": []},
 "escape":    {"kw": "Ball escape", "spec": ["#ballescape", "#willitescape"], "fam": ["#ballgames", "#physicsgames"], "nocore": []},
 "rps":       {"kw": "Rock paper scissors simulation", "spec": ["#rockpaperscissors"], "fam": ["#battlesimulation", "#whowillwin", "#eliminationgame"], "nocore": ["#physicsgames"]},
 "dominoes":  {"kw": "Domino chain reaction", "spec": ["#domino", "#chainreaction", "#rubegoldberg"], "fam": ["#satisfyingvideo", "#physicsgames"]},
 "rockets":   {"kw": "Space invaders survival", "spec": ["#spaceinvaders", "#rocketrace"], "fam": ["#survivalgames", "#classicarcade", "#whowillwin"], "nocore": ["#physicsgames"]},
 "cars":      {"kw": "Car race survival", "spec": ["#carracinggame", "#cargame", "#highway"], "fam": ["#survivalgames", "#whowillwin"], "nocore": ["#physicsgames"]},
 "vision":    {"kw": "Vision test", "spec": ["#visiontest", "#eyetest", "#braintest"], "fam": ["#gamechallenge", "#satisfyingvideo"], "nocore": ["#physicsgames", "#simulationgames", "#simulationgame"]},
 "melody":    {"kw": "Guess the song", "spec": ["#guessthesong", "#musicchallenge"], "fam": ["#bouncingball", "#satisfyingvideo"], "nocore": ["#simulationgames", "#simulationgame"]},
 "plinko":    {"kw": "Plinko game", "spec": ["#plinko", "#pickanumber"], "fam": ["#whowillwin", "#gamechallenge"], "nocore": ["#physicsgames"]},
 "territory": {"kw": "Territory war simulation", "spec": ["#territorywar", "#colorbattle"], "fam": ["#satisfyingsimulation", "#whowillwin"], "nocore": ["#physicsgames"]},
 "maze":      {"kw": "Maze challenge", "spec": ["#maze", "#mazegame"], "fam": ["#gamechallenge", "#puzzle"], "nocore": ["#physicsgames", "#simulationgames", "#simulationgame"]},
}


def keyword(fmt):
    return F[fmt]["kw"]


def _who(tag, index):
    return ("#whowouldwin" if index % 2 else "#whowillwin") if tag == "#whowillwin" else tag


def pick(fmt, index=0, christmas=False):
    f = F[fmt]
    chosen, roles = [], {}
    warns = []

    def add(tag, role):
        tag = _who(tag, index).lower()
        if tag in BANNED or tag in BLOCKED:
            return False
        fam = families(tag)
        for c in chosen:
            if tag == c or fam & families(c):
                return False
        chosen.append(tag); roles[tag] = role
        return True

    def rot(lst, k=0):
        n = len(lst)
        return [lst[(index + k + i) % n] for i in range(n)] if n else []

    cores = [c for c in CORES if c not in f.get("nocore", [])]
    spec_n = 0
    for t in rot(f["spec"]):
        if spec_n >= 2: break
        spec_n += add(t, "spec")
    for t in rot(f["fam"]):
        if add(t, "fam"): break
    for t in rot(cores):
        if add(t, "core"): break
    # compléments pour atteindre 5 : reste des spécifiques, des familles, puis des noyaux
    for t in rot(f["spec"], 1) + rot(f["fam"], 1) + rot(cores, 1):
        if len(chosen) >= 5: break
        add(t, "complement")
    # TikTok v2 option A (validated by Mathieu 30/11): 3 hashtags = 1 spec + 1 fam (may be #whowillwin/#whowouldwin) + 1 core
    tiktok = []
    for role in ("spec", "fam", "core"):
        for t in chosen:
            if roles[t] == role and t not in tiktok:
                tiktok.append(t); break
    for t in chosen:
        if len(tiktok) >= 3: break
        if t not in tiktok: tiktok.append(t)
    tiktok = tiktok[:3]
    if christmas:
        tiktok = tiktok[:2] + ["#christmas"]  # the seasonal tag replaces the core slot
    if len(tiktok) < 3:
        warns.append("moins de 3 hashtags possibles sans doublon de famille")
    # YouTube : 3 hashtags = sujet précis + famille (sans #who...) + noyau. YouTube n'affiche que les 3 premiers.
    yt = []
    for role in ("spec", "fam", "core"):
        for t in chosen:
            if roles[t] == role and t not in yt and not t.startswith("#whow") and len(yt) < ["spec", "fam", "core"].index(role) + 1:
                yt.append(t)
    for t in chosen:
        if len(yt) >= 3: break
        if t not in yt and not t.startswith("#whow"):
            yt.append(t)
    return {"tiktok": tiktok, "youtube": yt[:3], "keyword": f["kw"], "avertissements": warns}


if __name__ == "__main__":
    fmt = sys.argv[1]
    idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    json.dump(pick(fmt, idx), sys.stdout, ensure_ascii=False)
    print()
