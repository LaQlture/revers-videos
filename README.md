# Revers — histoires business (TikTok)

Chaîne TikTok **Revers** (@revers.eco) : « Le revers des boîtes qui font l'actu 📈📉 Histoires vraies, faits vérifiés. »
Claude produit chaque épisode de A à Z (sujet, vérification, script, voix, images, montage, description) ; la publication se fait **à la main** sur TikTok.

> ⚠️ Ce dépôt est **séparé** de `la-qlture-videos` et `enigmatik-videos`. Aucune automatisation de publication n'est branchée ici : rien ne part sur un autre compte.

## Fabriquer un épisode

```bash
pip install --break-system-packages faster-whisper numpy pillow   # ffmpeg requis
python3 engine/transcribe.py episodes/<ep>/assets/voice16k.wav episodes/<ep>/words.json small
python3 engine/render_story.py episodes/<ep> --frames 2,10,30      # aperçus dans episodes/<ep>/work/
python3 engine/render_story.py episodes/<ep>                       # rendu complet
ffmpeg -i episodes/<ep>/<sortie>.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=7 -c:a aac -b:a 192k out.mp4
```

Un épisode = un dossier `episodes/<nom>/` avec :
- `episode.py` : `SCENES` (fonds par tranche de temps), `overlays()` (chiffres, tampons, pastilles), `FIXES` (corrections des sous-titres), `SFX`, `OUTPUT`, `TOTAL`
- `words.json` : timings mot à mot de la voix (faster-whisper, modèle `small`)
- `assets/` : `voice.mp3` + images

## Règles de production (issues des tests et des retours)

**Sujet**
1. **Filtre anti-doublon** : avant toute production, chercher le sujet sur TikTok (recherche vidéo, en français). S'il existe **3 versions françaises ou plus dans le mois**, on passe au suivant.
2. Les bons gisements : histoires connues **en anglais** mais pas encore racontées en français. Les gros sujets d'actu française (ex. GiFi) sont déjà couverts par les médias.
3. Faits recoupés dans au moins deux sources sérieuses. Jamais d'invention.

**Script et voix**
- 65–85 s (au-dessus de 61 s pour Creator Rewards). Accroche forte dans les 2 premières secondes.
- Voix ElevenLabs **Lucas Doré – Casual Narrator** (`ULDw9NhSQODAHXxn70tR`), modèle `eleven_v4`, 1 seule prise.
- Nombres écrits en toutes lettres dans le texte envoyé à la voix.
- Fin : « Et toi, … ? Abonne-toi pour la prochaine histoire. » + « REVERS » à l'écran.

**Visuels**
- **Jamais plus de 5 secondes sur le même plan.** ~20 plans par épisode. Pas de fond uni derrière les graphiques : toujours une image.
- Images : générées (ElevenLabs `bytedance-seedream-4`, 1 génération, « no logos, no readable text ») ou photos **domaine public / CC0** (Wikimedia Commons, tailles de miniature standard 1920px/3840px). CC BY seulement si indispensable, avec la ligne de crédits fournie pour la description.
- **Pas de photos de personnes réelles** : fiche illustrée (silhouette + nom + rôle). **Pas de logos** : noms de marques en texte.
- Ne jamais coller un nom de personne réelle sur un visage généré.

**Son**
- Voix + musique de fond douce (atténuée sous la voix) + petits impacts sur les tampons. **Aucun bruit de transition** entre les plans.
- Normalisation à −14 LUFS.

**Description TikTok (modèle)**
```
📼 Épisode n°N · [Entreprise]   ← « n° », jamais « # » (TikTok le prend pour un hashtag)
[Phrase choc]
[Question pour les commentaires] 👇

#revers #histoire #business #[sujet1] #[sujet2] #[sujet3]
```
6 hashtags maximum. Cocher « contenu généré par IA ». Compte TikTok **personnel** (un compte Business n'est pas éligible à Creator Rewards).

## Épisodes

| Dossier | Publié | Épisode |
|---|---|---|
| `episodes/hs-juicero` | 29/11/2026 | Hors série (sans numéro) |
| `episodes/ep01-webvan` | 29/11/2026 | Épisode #1 |
| `episodes/00-blockbuster-netflix-reserve` | non publié | Réserve (sujet saturé en FR, déconseillé) |

Voir `SUJETS.md` pour les sujets testés, rejetés et à venir.

## Fin de vidéo : flèche « s'abonner » (02/12/2026)
- Plus de flèche vers le bas : `R.arrow_follow(c, t0, t)` (style C validé : pointillés arrondis qui arrivent à l'horizontale sur l'avatar + « + » de TikTok, tirets qui défilent, petit rebond).
- Calibrage iPhone : vidéo agrandie x1,33 et rognée ~54 px de chaque côté ; avatar ≈ (957, 1068), « + » ≈ (957, 1119) en pixels vidéo.
- Zone sûre texte : x 60 → 880, y 150 → 1650. Sous-titres centrés à x = 480, largeur max 760.

## YouTube Shorts (chaîne « Revers Eco », Buffer channel 6b106cd58541f09ecb21d5fd)
- Vidéos hébergées dans `publies/` (lien raw GitHub, dépôt public) ; limite YouTube : 2 Shorts par 24 h glissantes.
- Juicero (hors série, photos CC BY sans crédits retrouvés) : NON publié sur YouTube (décision du 02/12).
- Rattrapage : 02/12 20 h 25-34 Webvan + Pets.com (publiés) ; 03/12 20 h 40-45 Iridium + MySpace (programmés) ;
  04/12 ~20 h 50 : épisodes n°5 et n°6 ; 05/12 ~21 h : n°7 seul ; puis 1 Short par jour à 12 h dès le 06/12.
- Titre YouTube : « <Sujet> : <punchline chiffrée> | Revers n°N » ; catégorie Education (27), isAiGenerated, pas pour enfants.
- TikTok : toujours livré dans la conversation, posté à la main à 12 h.
- Validation (02/12) : chaque nouvel épisode est d'abord créé en BROUILLON Buffer (saveToDraft) et envoyé dans la conversation.
  Rien ne part sur YouTube sans le « go » de l'utilisateur ; après le go → publication immédiate (ou à l'heure prévue si la limite 2/24 h l'impose).


## Règle des écrits à l'écran (02/12)
Les incrustations ne répètent jamais ce que dit la voix (doublon avec les sous-titres). Elles ajoutent une info : un chiffre dérivé, un contexte, une date, un visuel (symboles, barres, chargement).

## Sous-titres validés (02/12)
Phrases entières de 2 à 6 mots écrites à la main par épisode (`SUB_PHRASES`), jamais un mot seul ni un bout de phrase orphelin, 2 lignes max, centrées (largeur ≤ 680 px), mot-clé en rouge (perte) ou vert (réussite).

## DA d'ouverture (02/12)
Chaque vidéo commence par un gros chiffre écrit en titre (ex. « 135 millions de dollars »). Ce titre sert de sous-titre pour la 1re phrase (`SUB_TITLE_FIRST = True`) ; les sous-titres commencent à la phrase suivante.

## DA officielle depuis l'épisode n°5 (02/12)
Style illustré minimaliste « Papier » : fond crème, illustrations au trait noir avec aplats doux (sable, bleu ciel, rose, vert menthe, jaune), rouge = perte, vert = réussite. Une illustration par plan (2–5 s), pas d'image IA, pas d'écrit en incrustation hors titre d'ouverture. Code : `episodes/ep05-boo/slides_riche.py` + `make_video.py`.

## Voix (03/12)
On reste sur **eleven_v4** (Lucas Doré). Test Turbo v2.5 refusé par l'utilisateur (moins bonne, et même prix via le connecteur).

## DA retenue (03/12, après test Netflix)
- Images **générées sur Canva** (generate-image, PORTRAIT_9_16, « no text, no logos »), récupérées en pleine résolution via un design de travail Canva + export PNG. Aucun crédit ElevenLabs pour les images ; décompte sur la limite IA Canva.
- **Chaque plan a son image unique** : jamais la même image réutilisée dans une vidéo (une génération par plan, ~20-25 par épisode).
- Voix eleven_v4, sous-titres en phrases (blanc + contour noir, mots-clés rouge/vert), titre chiffré d'ouverture, flèche animée vers l'abonnement.
- Script de montage : `episodes/ep06-netflix/make_canva.py`.
