# Cover notes: Seoul handscroll post

## Final cover (owner pick, 2026-12-08): F1, painting only, no text

Owner: "글자 너무 구려 그냥 글자는 빼고 그림만으로 가자. F1으로". The cover is the F1 crop (dusk into
night: N Seoul Tower, the hillside, the neon street), full-bleed, with no title, no lettering and no
scrim. That puts this post back on the blog's default rule: no title, no numbers on the cover. The
title-on-cover override below is reverted; it is kept only as history. `fcover.py --cover` renders
`img/posts/20261210/cover.jpg` from 8K box (58800, 0, 19342, 10880), with the tower near the left
third and the night sky still on the right. The title variants (A to F) were not shipped; their
scripts stay (`cover.py`, `title.py`, `fcover.py`).

## (Reverted) Owner override (2026-12-08): this cover carries a title

The blog's cover rule is "no title, no numbers". For this post the owner picked cover A (the loupe)
and asked for exactly one line of text on it: **Gemini Nano Banana 3**. Owner, verbatim:
"(A)가 제일 좋은데 표지에 글은 Gemini Nano Banana 3 라고만 빡 적어주면 좋을 것 같아 글자 강조되게
디자인적으로 이쁘게? 폰트나 뭔가 더 단순 글자 아니고 AI 글자여도 좋고 use case들 조사해서 진행해줘".
The owner then asked for layout E (scroll full-bleed on top, an inset of the reunion below).
(Superseded by the final pick above.) Still no numbers, no logos, no sparkle
mark: type only.

## Files

- `cover.py --bases` writes the text-free bases `base/A.png`, `base/E.png` (window ticks),
  `base/E0.png` (no ticks). `title.py` sets the title and writes `img/posts/20261210/cover-title-*.jpg`.
- Layout E is truthful: the white marker on the strip is exactly `E_SRC` = (75900, 9050, 1800, 1200)
  in 8K scroll pixels, and the inset shows that region and nothing else. The strip shows scroll x
  55000 to 87048 at 0.050 cover px per scroll px; the inset shows its region at 0.333, so the inset
  magnifies the strip 6.7x (one third of full 8K resolution). Ticks mark the window boundaries
  (multiples of the 8K stride) that fall in the span.
- `lettering/gold-brush.jpg` (variant C, E) and `lettering/title-slip.jpg` (D) are Nano Banana 3
  outputs, prompted on a flat black ground and composited, so the painting stays pixel-identical.
  Spelling checked by eye: "Gemini" / "Nano Banana 3", exact.

## Fonts (both SIL Open Font License 1.1, licence text next to each file in `fonts/`)

- Playfair Display (Claus Eggers Sorensen), variable `wght`, Black and Bold instances.
- Instrument Serif (Instrument), Regular.

## What strong title-over-art covers do (research notes)

- Title sits in real negative space, not over detail: a study of 100 top-selling TTRPG covers found
  two thirds set the title over a calm or textured area, and the few that set it over busy art were
  hard to read. https://medium.com/drivethru/5-best-practices-for-ttrpg-cover-thumbnails-a9f75ce23165
- Test at thumbnail size: the title should still read as words at about 150 to 200 px wide.
  https://dev.to/raxxostudios/designing-ai-thumbnails-6-layout-rules-that-survive-1024x576-crops-1nn2
- Keep the treatment off the letterforms' legibility: foil, emboss and brush texture help only when
  they don't sit on top of the title; clear value separation from the ground matters most.
  https://brand.discoveryplus.com/brand-identity/key-art-guide/
- Platforms crop and overlay: keep type away from edges and corners (OG/LinkedIn 1200x630 trims a
  16:9 cover top and bottom). https://pbsdistribution.org/wp-content/uploads/2024/08/KeyArt_BestPractices_Deck_121423_Docs.pdf
- Dark-first launch art (Linear, Vercel): a near-black ground, one large headline face, slightly
  lifted off pure white, a faint glow at most. https://webtrends.pages.dev/posts/linear-landing-page-breakdown
- Gemini's own launch look is a plain sans with gradients; we deliberately avoid imitating it
  (no gradient wordmark, no sparkle). https://www.dezeen.com/2026/05/19/google-rolls-out-neural-expressive-redesign-of-gemini-ai-tool/
- East Asian painting convention: the title is written into the work, as calligraphy that belongs to
  the painting, traditionally beside it (upper right on a hanging piece, a paper slip on the outside
  of a handscroll). Brush or slip lettering ties the type to the scroll.
  https://www.koreajoongangdaily.com/korea/blurring-the-lines-between-writing-and-art-a-new-exhibition-features-calligraphy-in-its-many-forms/11355052

## Layout F (owner option, 2026-12-08): the painting alone

Owner: "아니면 그냥 전부 사진으로만 넣을까? 확대 이런거 빼고...?" No loupe, inset, marker or ticks;
the painting full-bleed plus the title. `fcover.py` writes F1 (dusk into night, x 60300 to 79642,
full height), F2 (the night reunion, 3700 x 2081 at 74300, 8700), F3 (the rainy market, 8800 x 4950
at 35600, 3300), and F1t (typeset). The gold brush lettering is composited opaque with a soft dark
halo, and a soft black gradient scrim from the top (F1, F3) or left (F2) keeps it legible.

## Refresh after seoul-scroll 6278e52

All tif-derived figures, covers and bases were re-rendered from `.cache/scroll8k.tif`
(13:59:49, newer than every `out/win/*_8k.png`). Sign totals from `data/sign_clusters.json`:
117 board edits at about 108 distinct positions, 13 of them plain or pictogram. Image calls in
`data/spend.jsonl`: 163.

## Before the blog PR: check the links

The post and announce.md link the viewer at https://bzantium.github.io/seoul-nano-banana-3/ and
the repo at https://github.com/bzantium/seoul-nano-banana-3. Both go live only after launch and the
owner's OK. Before opening the blog PR, check that both return 200 (and the viewer with `?lang=en`).
The checks link now points at the README anchor `#how-it-was-checked` (done 2026-12-08).

## Evidence for "why it had to be 3" (probed 2026-12-08)

The post says Nano Banana 2.1 has no upscale task and stops at 4K. Two direct probes of
`gemini-nano-banana-2.1` on 2026-12-08, both rejected with HTTP 400 and no charge (ledger:
`~/project/gemini-nano-banana-3/ledger.jsonl`, demo "probe2", lines 110 and 111):

- 05:34:24Z, image_size 8K: "Unsupported image_size '8K'. Supported values are: 1K, 2K, 4K, 512,
  512P, 512PX."
- 05:34:25Z, upscale task: "image_config.task UPSCALE is not supported for model
  models/gemini-nano-banana-2.1."

The post makes no claim about the hard-mask edit being exclusive to 3 (owner decision).

## Title (owner pick, 2026-12-08)

"A Gigapixel Day in Seoul, Painted with Nano Banana 3". The owner rejected "Too Big to Paint at
Once" and asked for a title that shows off Nano Banana 3; the post was reframed as a showcase
(capability first, fixes as practical lessons, limits still stated). Alternatives considered:

- "Nano Banana 3 Can Paint a Whole City: A Gigapixel Day in Seoul"
- "What Nano Banana 3 Can Paint: One Day in Seoul, Dawn to Night, Nearly a Billion Pixels"
- "Nano Banana 3 at Gigapixel Scale: A Seoul Handscroll You Can Zoom Into" ("forever" dropped:
  the viewer stops at one image pixel per screen pixel)

The slug stays `seoul-handscroll-nano-banana-3` (the permalink comes from the file name).

## Assets to refresh before publishing

- The unroll clip is not in the post (owner: the unrolling belongs only on the showcase page).
  The post opens with `scroll.jpg`, a still of the whole painting already open, resized from
  `.cache/scroll8k.tif` to 3200 px wide; re-render it if the stitch changes.
- The post's checks link points at the companion repo README section
  https://github.com/bzantium/seoul-nano-banana-3#how-it-was-checked, which links on to
  `docs/checks.md#seams`, `#signs` and `#the-viewer`. Check the repo page returns 200 and the
  anchor resolves, along with the showcase URL.

## Banned-term check (run before the PR)

Owner-approved (launch email): once the announcement is live, the post may say the model was tested
in the "Gemini API Early Access Program". "Early access" is allowed only in that one sentence of the
post (motive paragraph) and in the LinkedIn and X drafts. Always banned: the codename, the EAP model
id, the API revision header, "EAP" as an abbreviation, "trusted tester", and any cost or billing.

```sh
P=_posts/2026-12-09-seoul-handscroll-nano-banana-3.md
# must print nothing
git diff origin/main -- . ':!*.jpg' ':!*.png' ':!*.ttf' ':!scripts/posts/seoul-handscroll/NOTES.md' \
  | grep -inE 'paper.?volcano|-eap\b|\bEAP\b|api.?revision|trusted tester|\$[0-9]|billing|\bcost\b'
# must print 1 (the motive sentence)
grep -ic 'early access' "$P"
```

## Schedule (2026-12-08)

The post goes out 2026-12-09 09:00 KST (`_posts/2026-12-09-seoul-handscroll-nano-banana-3.md`); the RL
post moved to 2026-12-10. Images stay in `img/posts/20261210/` (the 20261209 folder is the RL
post's). The PR goes up after launch, once the showcase and repo URLs return 200.

## Rewrite plan (owner, 2026-12-08): one combined post

The living layer and the hidden-secrets game join the scroll post as ONE post and ONE repo (seoul-nano-banana-3). Rewrite and polish only after the builds are final. The owner wants the wording reworked; these notes are raw material, not copy.

- Arc: paint (19 windows, 8K upscale) → fix (hard-mask edits: signs, 光化門/興禮門, egret beak, anatomy) → lift (segmentation: Cheese, balloons, rider, boat; decomposition: occluder mattes behind clouds, bins, rocks) → move (transparent background plus character consistency; code drives motion registered to the painting) → hide (10 zoom-revealed secrets, a mini-game with a collection book).
- Wow point candidate: one request returns a ready-to-animate 8-frame sheet. Same cat across frames (heights within 2%), a coherent walk cycle, a clean grid, native alpha, the scroll's ink style. Separate calls would drift and jitter. This is NOT a named NB3 feature: describe it as a way of using NB3 (transparency, consistency, layout in one request). Be honest that baseline alignment is done in code and that the style restyle picked 1 of 4 variants.
- Contrast with video generation: frames registered pixel-exact to the painting, free zoom and pan, replayable, small assets (tens of KB). A video model would redraw the scene and can't be zoomed.
- Shortfalls to cover with how they were overcome:
  - sprites too crisp and sticker-like → detail-level match, grade, edge decontamination, NB3 restyle;
  - halos +7..+45 L → about 0;
  - two-Cheese continuity bug → the one-actor rule plus a test;
  - signs too sharp → whole-window re-upscale from 2K;
  - native-8K redraw probe: no extra detail, and it changed 興禮門 → stayed with the upscale.
- Five NB3 features shown across the two parts: hard-mask editing, 2K→8K upscale, segmentation, layer decomposition, transparent background.
