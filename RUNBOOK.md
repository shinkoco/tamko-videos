# Tamko daily run

## ⚠️ PUBLICATION 100 % AUTOMATIQUE (décision de Mathieu, 26/11, toutes les chaînes)
Cette règle prime sur tout le reste. TikTok (Zernio) et YouTube (Buffer) sont programmés pour publication automatique : jamais de brouillon (`draft`, `saveToDraft`), jamais de mode notification (`schedulingType` reste "automatic"), aucune publication à la main demandée à Mathieu. hub/tamko.json → channel.drafts reste vide ou absent. En cas d'échec : ne pas se rabattre sur un brouillon, le signaler dans les alertes.

## ⚠️ COMMUNICATION : SILENCE ET HUB (décision de Mathieu, 30/11/2026)
Mathieu ne lit pas les récaps. La réponse finale de la tâche tient en UNE ligne : « TAMKO : OK ». Écris 2 à 3 phrases en français (quoi, et ce que Mathieu doit faire) si, et seulement si, il y a une erreur ou un GROS blocage non résolu (TikTok ou YouTube non programmé après réessai, compte Zernio ou Buffer déconnecté, génération ou push impossible), en plus de l'alerte du HUB. Aucun récap, aucune liste de vidéos, aucune statistique, aucun lien, pas de Slack.
Tout passe par le HUB (hub/tamko.json) : `alerts` (racine) = UNIQUEMENT les erreurs et gros blocages non résolus, préfixées « Tamko : », liste vide sinon ; `channel.notes` = tout le reste en phrases courtes (décalage automatique d'un Short, limite YouTube, vidéo remplacée, format qui a échoué une fois puis réussi), remplacées à chaque passage ; `channel.analyses` = les analyses pour Mathieu, affichées dans l'onglet ANALYSES du HUB (voir « HUB v2 » plus bas).

Daily routine for @tamkoplay (TikTok + YouTube Shorts), run by a scheduled Claude session.

1. Clone the repo: `git clone --depth 1 https://github.com/shinkoco/tamko-videos /home/claude/tamko-videos`.
2. Check the tools: `python3 -c "import numpy, PIL"` and `which ffmpeg`. If one is missing: `pip install --break-system-packages numpy pillow`.
3. Generate: `cd /home/claude/tamko-videos/engine && python3 daily.py ../videos 2`.
   This writes 2 videos plus `../videos/manifest.json` (file, format, caption) and updates `engine/history.json`.
4. Clean up: delete every `videos/tamko_*.mp4` whose date stamp (`tamko_YYYYMMDD_...`) is more than 3 days old.
5. Commit and push to `main`: `git -c push.negotiate=true push`.
6. For each manifest entry, publish on TWO tools (Tamko YouTube now lives on Buffer, NOT Zernio; Zernio keeps only the TikTok accounts):
   6a. TikTok via Zernio: `call_tool` name `posts_create_post` with:
```json
{"content": "<caption>",
 "media_items": [{"type": "video", "url": "https://raw.githubusercontent.com/shinkoco/tamko-videos/main/videos/<file>"}],
 "scheduled_for": "<TIKTOK_TIME>", "timezone": "Europe/Paris",
 "platforms": [{"platform": "tiktok", "accountId": "6af7635df038e4d78c1b8569", "scheduledFor": "<TIKTOK_TIME>"}],
 "tiktok_settings": {"privacyLevel": "PUBLIC_TO_EVERYONE", "allowComment": true, "allowDuet": true, "allowStitch": true,
   "contentPreviewConfirmed": true, "expressConsentGiven": true, "videoCoverTimestampMs": 20000}}
```
   6b. YouTube Short via Buffer: `create_post` with channelId "6afc52e4ece6dfde5ff748bf" (Tamko Arcade, org 6afa0ec6b734c24f5af94d04 — shared with Partners in Vice, never touch its channels), schedulingType "automatic", mode "customScheduled", dueAt "<YOUTUBE_TIME>" as ISO with Paris offset (e.g. 2026-11-18T17:00:00+01:00), text "<yt_caption>", assets [{"video": {"url": "<same raw URL>"}}], metadata {"youtube": {"title": "<yt_title>", "categoryId": "24", "madeForKids": false, "privacy": "public", "isAiGenerated": false}}.
   Buffer free plan: max 10 scheduled posts for the whole org (shared with Partners in Vice) — only schedule the current day's 2 Shorts.
   Times are local Paris time written as "YYYY-MM-DDTHH:MM:00" (timezone Europe/Paris), optimised per platform:
   - Video 1 (morning slot): TikTok 08:00, YouTube 17:00 the same day.
   - Video 2 (midday slot, added 2026-11-19): TikTok 13:00, YouTube 19:00 the same day.
   - Video 3 (evening slot): TikTok 20:00, YouTube 22:00 the same day.
   (3 videos per day since 2026-11-19.)
   If a TikTok time has already passed (or is less than 20 minutes away), use the next day for both times of that video.
   WARNING: when updating an existing Zernio post with `platforms`, always resend the FULL platform objects, otherwise Zernio wipes them.
   Visual charter (2026-11-19, freelance avatar+banner, option B light): starry night backdrop replaces flat BG (brand_bg in watermark), glossy cyan titles with gold rim, new flat mascot, small gold/cyan clouds in corners, endcard = mascot + TAMKO logo + "Follow for a new game every day!". Priority to the game: no big mascot in the header. Header block lifted 55 px (lift_header) right under the TikTok top bar (~150 px hidden).
   YouTube Short = the manifest's yt_file (2x speed, ~30-40 s) with yt_title and yt_caption (full description: Sound on, 100% code, question, hashtags). TikTok = ALSO the yt_file (2x speed, ~30 s; since 22/11/2026, for retention) with caption. Never post the 60 s file anymore.
   Hashtags & keywords (v2, 30/11/2026): see HASHTAGS.md. daily.py now calls engine/hashtags.py: the manifest gives "caption" (short, ~95-135 chars: format keyword + hook + 3 hashtags), "yt_title" (keyword first), "yt_caption" (keyword + hook + question + exactly 3 hashtags, no branding line, never #shorts) and "hashtags". Short captions are Mathieu's choice (option A, 2026-11-30): never lengthen them. Publish these fields AS THEY ARE: never add, remove or reorder hashtags by hand, never add #shorts / #fyp. The old lists TAGS / BROAD / YTAGS / GENTAGS of daily.py and the HUB data.json keywords.tamko are no longer used.
   Stats: TikTok from Zernio analytics; YouTube from Buffer (get_aggregated_post_metrics / list_posts on the Tamko channel).
7. Report: NOTHING in the conversation (see « COMMUNICATION : SILENCE ET HUB » at the top): final answer = « TAMKO : OK », or 2-3 sentences only for an error / major blocker. Everything else goes into hub/tamko.json.

Format engine: `engine/formats/*.py — 19 formats (plinko, territory, maze added 2026-11-19): dup, battle, race, rings, survival, ducks, rockets (top-down space-invaders survival), cars (top-down highway survival; the old circuit race is retired), rps, meteors, grow, dominoes, vision, escape, press, melody (melody uses PUBLIC-DOMAIN tunes only) (rotation: no format from the last 8 videos)`. Settings are passed in the `TP` environment variable (JSON).
Brand: Lilita One (titles), Fredoka (body text), palette A (night background #0E101E, yellow #FFCD3C, blue #3CAAFF, red #FF5A6E), watermark on the left at mid-height.

Seasonal themes: engine/brand.py switches automatically by date (THEME). Christmas = 1–26 December: snowy night-blue background, gold title, icy-blue call to action, animated falling snow and a blinking garland, plus 🎄 and #christmas in the TikTok caption. Can be forced with the env var TAMKO_THEME=christmas.

Quality check: after ANY change to the engine, run `python3 engine/qa.py /tmp/qa` (renders all 16 formats, ~11 min) and only push if it prints ALL GOOD. daily.py now switches to another format if one keeps failing, instead of stopping the day.


## Comment pop-up (since 24/11/2026, option A validated by Mathieu; placement option C and centred header since 26/11/2026)
The first CTA of each video is no longer drawn under the subtitle: it pops up as a TikTok-style comment bubble ("@tamkoplay asks: ...") at 3-8 s and 30-35 s (1.5-4 s and 15-17.5 s in the short). Placement C: small card (scale .78) centred on HX=360 at y=830, above TikTok's caption zone; the title and header lines are centred on HX (true screen centre), the action elements stay on AX=340. Lines below the subtitle move up (close_gap). Result CTAs (WINS!, FREE!...) are still drawn in the header. Code: brand.py cta() / comment_pop() / close_gap().

## HUB v2 (since 25/11/2026) — hub/tamko.json → "channel"
Principle: FEW stats, only those that say whether the channel grows and WHAT PEOPLE WANT TO SEE. No Instagram. Never invent a number (null if unknown).
- growth: followers (Zernio accounts_get_follower_stats), goal 1000, followers_delta (vs D-7), followers_note (1 short sentence), views_7d / views_prev_7d (TikTok, Zernio analytics_get_daily_metrics with attribution "received", sum of the last 7 days / the 7 before), avg_views (avg views per TikTok video published in the last 7 days), avg_watch (mean of igReelsAvgWatchTime/1000 over the same videos, 1 decimal), avg_note, yt_views_7d / yt_views_prev_7d / yt_avg_views (Buffer list_posts includeMetrics, Shorts sent in each 7-day window; ignore a Short at 0 views sent less than 24 h ago), yt_note.
- insights: groups_title "Par type de jeu"; streamers = game types [{label, value = avg TikTok views, detail "n vidéos · YouTube X" (X = avg YouTube views or —)}] sorted desc; formats = short vs long etc. [{label, value, detail}]; slots = TikTok times Paris [{label, value, detail, group:1}]; takeaways = 3-4 DECISIONS (keep / stop / test), always one about YouTube, flag small samples; top = 3 best videos [{title, views, detail with platform}].
- trend: last 7 rolling days, labels "dd/mm", series.TikTok = views per day (same daily_metrics call).
- Keep today, upcoming, alerts (and warmup if present). Do NOT write kpis, engagement, best_time, keywords anymore.

## HUB v2: onglet ANALYSES et notes (since 30/11/2026)
- channel.analyses = list of entries {date "AAAA-MM-JJ", title, tag, summary, points [..], decisions [..]}, shown (most recent first) in the ANALYSES tab of the HUB. Add an entry EVERY MONDAY (review of the last 7 days: TikTok and YouTube views and followers, average views and watch time per game type, short vs long, per hashtag / per core hashtag from HASHTAGS.md; decisions keep / remove / test; never an invented number) and one entry when a sample becomes usable or a clear change appears. No entry the other days. Keep the 12 most recent. NEVER delete the two 30/11 entries (hashtag study, first weekly review).
- Hashtag verdicts: only from 6 videos per hashtag; remove one used at least 6 times and under 60 % of the general average; keep one more often when above 130 % (HASHTAGS.md, « Mesure »).
- channel.notes = list of short sentences (no urgency), replaced at each run. alerts (root) stay reserved for errors and major blockers.
