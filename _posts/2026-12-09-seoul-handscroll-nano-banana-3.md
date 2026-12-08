---
title: "A Gigapixel Day in Seoul, Painted with Nano Banana 3"
subtitle: "One painting of Seoul from dawn to night, nearly a billion pixels, and a cat named Cheese who steps out of a poster and walks through it."
description: "Nano Banana 3 painted a 0.95-gigapixel Seoul handscroll, then lifted a cat out of it and made her walk. How each step was built, and what it took to fix."
date: 2026-12-09 09:00:00 +0900
image: /img/posts/20261210/cover.jpg
thumb: /img/posts/20261210/thumb.jpg
image_alt: "Evening in the painted Seoul scroll: N Seoul Tower on its hill against a sunset sky that turns to night blue on the right, above a hillside of houses and a busy neon street of food tents and karaoke signs"
tags: [Gemini, Nano Banana, Image Generation]
---
*A Day in Seoul* (서울의 하루) is one painting of a whole day in the city, made with Gemini Nano
Banana 3. It reads from left to right like a Korean handscroll: misty peaks and palace roofs at
dawn, a market in the rain, a picnic on the Han River, a neon street at dusk and a moonlit river at
night. It is nearly a billion pixels, and it stays one picture: the light turns from dawn to night
without a break, no joins show, and the signs are readable when you zoom all the way in.

<figure class="photo">
  <img src="/img/posts/20261210/scroll.jpg" alt="The whole painting in one strip, read left to right: misty peaks and the palace at dawn, office towers and a stream in the morning, a rainy market at noon, the Han River in the afternoon, Namsan Tower at sunset and a moonlit river at night." width="3200" height="400" loading="lazy">
  <figcaption>The whole scroll, dawn on the left, night on the right.</figcaption>
</figure>

Near the left end, outside a bakery at dawn, a poster asks for a lost cat named Cheese (치즈). Near
the right end, at night, a girl has found her. In the [showcase](https://bzantium.github.io/seoul-nano-banana-3/),
a deep-zoom viewer that works on a phone, Cheese steps out of that poster and walks through the
day to the girl's arms, while a balloon drifts off, a delivery rider pulls away and rain falls on
the market. The painting never turns into a video: every frame is the same zoomable image with a
few small actors drawn on top.

I made this during the Gemini API Early Access Program for
[Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/).
I wanted to see how far one picture could go: a city scroll in the spirit of *Along the River
During the Qingming Festival* (청명상하도), dense enough that zooming in keeps paying off, and then
alive enough that you would follow a cat through it. AI panoramas stitched from pieces usually give
themselves away at the seams, and AI animation usually redraws the scene. I directed the build: I
chose the style and the stories, looked at every checkpoint and sent back what was wrong. Coding
agents wrote and ran the pipeline under that direction.

The post follows the build in order: paint the scroll, fix what came out wrong, lift Cheese out of
it, make her move, and <!-- HUNT -->hide a few folk-tale creatures in it for readers to find. Each
step leans on a different Nano Banana 3 feature.

> **TL;DR: Nano Banana 3 can build one coherent picture at nearly a gigapixel, and bring parts of it to life**
> - **Paint.** One wide layout, repainted in overlapping windows that keep their neighbour's edge,
>   then upscaled from 2K to 8K, so the joins don't show.
> - **Fix.** Mask edits that touch only a sign, a figure or a stray scribble; text read back
>   strictly at 8K before it counts as right.
> - **Move.** Segmentation and layer decomposition lift a figure out cleanly; one request returns a
>   ready-to-animate 8-frame walk cycle on a transparent background, in the scroll's ink style.
> - [Open the showcase](https://bzantium.github.io/seoul-nano-banana-3/) and follow Cheese.

## Nineteen windows, one painting

A single generation can't hold a billion pixels, so the scroll is built in layers of detail, each
one using a feature of the model:

- **Wide aspect ratios.** One 8:1 master, 11,264 by 1,408 pixels, holds the whole day's layout,
  so every later step only adds detail.
- **Mask editing.** The master is cut into 19 overlapping windows, each repainted at 1,530 by
  2,720. Before a window is painted, its edge is replaced with the finished neighbour's pixels, and
  a hard mask keeps those pixels exactly as they are, so the two windows already agree where they
  meet.
- **Upscaling.** Google's launch post describes "options to upscale up to 4K and 8K"; here each
  window grows 4x per side, from 2K to 8K, adding brush and paper texture without moving anything.
  The previous model, Nano Banana 2.1, has no upscale task and stops at 4K, and this pipeline
  needs that step.
- **Text rendering.** Shop signs in Hangul and palace boards in hanja come out readable, once each
  board is checked and, where needed, repainted (next section).

<span class="only-light"><img src="/img/posts/20261210/pipeline.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/pipeline-dark.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span>

The stitched windows become deep-zoom tiles for an [OpenSeadragon](https://openseadragon.github.io/)
viewer. Zoom in and the day keeps going: blue mist over the palace, a grey shower over the noon
market with steam rising from the stalls, gold on the river, a red sky behind Namsan, karaoke neon
at night. Eleven small stories hide along the way, from a heron stealing a gimbap to a yellow
balloon that slips away at a morning bus stop and turns up caught on N Seoul Tower's antenna at
sunset.

## Fixing it with a mask, one sign at a time

The first full scroll looked right from a distance and wrong up close. Every fix used the same
tool: a mask edit that repaints only the masked pixels and leaves the rest of the window alone.
The checks behind each fix, with numbers, are in
[the repo](https://github.com/bzantium/seoul-nano-banana-3#how-it-was-checked).

**Signs that spell nothing, or the wrong thing.** Many boards first came out as letters that spell
nothing, so they were repainted, sign box only, with the exact text in the prompt. Then I noticed
the palace gate reading 찻집, "tea house": legible, and wrong. Since then every board is named for
its building: hanja for the palace, trades for the market.

<span class="only-light"><img src="/img/posts/20261210/signs.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs-dark.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." loading="lazy"></span>

**Signs that change during the upscale.** Small Hangul and hanja could come back from the 8K
upscale too sharp or with a stroke changed. Those boards were repainted directly at 8K and
softened to match the brushwork around them, and a sign only counted as fixed when a Gemini Pro
model, told to transcribe exactly what it saw, read it back letter for letter twice.

**Figures that came out weak.** In the busiest scenes some people had smeared heads or melted
legs. A people pass repainted each figure inside its own small mask, matching its sharpness to the
brushwork around it; a figure that still failed the check kept its original pixels.

**Signatures that weren't signatures.** The model had scattered a few scribbles that look like an
artist's mark, on a wall, a bush, a crate. Each was painted out with the background around
it.

<figure class="photo">
  <img src="/img/posts/20261210/fixes.jpg" alt="Three before and after pairs from the final scroll: a market vendor with a blank face and a child with no clear body become a smiling vendor and a child walking with a bag; a woman whose legs melt into her shopping bag gets two legs and a skirt; a scribbled A+ on a wooden crate is painted out." width="1200" height="1665" loading="lazy">
  <figcaption>Before (left) and after (right): two figures from the rainy market, and a fake signature on a crate.</figcaption>
</figure>

**Joins that showed, and a shortcut that didn't work.** In four windows a vertical break first
showed where the kept edge met the new painting; redoing those with both neighbours' edges locked
removed it. I also tried asking for a window redrawn straight at 8K instead of upscaled: it added
no detail, and it changed a character on another palace gate's board (興禮門), so the scroll stayed
with the upscale.

## Lifting Cheese out of the poster

To make the painting move, something has to come out of it, and leave nothing behind. At dawn
there is no painted cat at the bakery, only the poster, so Cheese steps out of the poster drawing
itself.

Two features do the lifting. **Segmentation** (the launch post's "isolate anything") returns just
the figure on a transparent background, at its exact position and with its brush edges. **Layer decomposition**
("split any image into layers") returns the scene with the figure removed, which becomes the patch
under where she stood, so the poster is left blank instead of holding a ghost cat. The same split
gives the mattes of things a walker should pass behind: a cloud, a bin, a rock, a lamp post. The
mattes are used only as masks; the pixels always come from the painting, so nothing changes until
someone walks behind them.

<figure class="photo">
  <video class="anim" data-anim muted loop playsinline preload="none" poster="/img/posts/20261210/stepout.jpg" aria-label="At the dawn bakery, the cat on the lost-cat poster climbs out, leaving the poster blank, and walks along the wooden crates to the right."><source src="/img/posts/20261210/stepout.mp4" type="video/mp4"></video>
  <figcaption>Step 1 of Cheese's day: she leaves the poster and walks the crates. The poster stays blank behind her.</figcaption>
</figure>

## One request, eight frames

The motion rests on a single request. The cat in the girl's arms at night is painted into the
scroll, so I gave Nano Banana 3 that cat as the style reference and the poster drawing as Cheese's
look, and asked for a sprite sheet of her walking: eight frames of one walk cycle in a 4 by 2 grid,
side view, on a transparent background. The first answer was already a usable walk cycle.

<figure class="photo">
  <img src="/img/posts/20261210/sheet.jpg" alt="Eight frames of an orange-and-white tabby cat walking to the right, in a clean 4 by 2 grid on a transparent background shown as a checkerboard; the cat is the same size and markings in every frame, drawn with a dark ink outline and flat watercolour washes, and the legs step through one gait cycle." width="1600" height="900" loading="lazy">
  <figcaption>The walk sheet as used, from one request; the checkerboard shows the transparent background.</figcaption>
</figure>

It is the same cat in every frame, so the loop doesn't flicker the way separately generated
frames would; the legs step through one gait in order; the grid is clean, so slicing is trivial;
and the background is real alpha with the brush edge kept (the launch post's "make any background
transparent"), so there is no keying and no white fringe. Two parts are mine, not the model's: code
lines the frames up on the paw line before they play, and the sheet above is a second pass. The
first one was cleaner than the scroll, so I asked for it again in the painting's ink and kept the
best of four.

Each frame is then drawn at fixed pixel coordinates on the painting. That is the difference from
asking a video model for "the cat walks down the street": a video model would redraw the whole
scene into a clip at one resolution. Here the painting stays exactly as it is, you can still zoom
and pan while she walks, and her whole walk cycle is one small image.

<figure class="photo">
  <video class="anim" data-anim muted loop playsinline preload="none" poster="/img/posts/20261210/reunion.jpg" aria-label="At night, under a lost-cat poster on a lamp post, Cheese comes out from behind a red bin and walks into the arms of a girl crouching on the pavement, who hugs her."><source src="/img/posts/20261210/reunion.mp4" type="video/mp4"></video>
  <figcaption>Step 13: from behind the bin into the girl's arms. The hug at the end is the original painting.</figcaption>
</figure>

**Cheese's Day** (치즈의 하루) is the tour that ties it together: 13 steps from the poster at
dawn to the reunion at night, passing every hidden story on the way. At some steps Cheese plays a
scene (sheltering from the rain next to two kids at a market stall, watching kites by the river);
at others she walks past while the camera frames a story. The small actors work the same way: the
balloon and the delivery rider are lifted out of the painting, the rain is generated on a
transparent background, and the painting returns to its still state when you leave the tour.

Getting there took three real fixes:

- **Too crisp, and haloed.** The first Cheese read as a sticker: cleaner and sharper than the
  painting, with a light rim around her and around the cut-outs. Besides the restyle, each scene
  bakes her at the size she is drawn, graded to the light there, with the light fringe cleaned off
  the edges, until the rims measured as gone.
- **Two Cheeses.** A screenshot I took showed two cats on the dawn crate. The page had loaded
  the animation script eight times, so eight engines drew on top of each other. It now loads once,
  and a test checks that there is never more than one Cheese on screen.
- **Popping in.** A cat that appears out of nowhere breaks the spell, so each walk starts while the
  camera is still travelling, from a spot the previous view can't see.

<!-- HUNT:START -->
## Folk-tale creatures, hidden at the deepest zoom

The last layer is a small game. Ten creatures from Korean folk tales are painted into the scroll:
a dokkaebi (goblin) on a stool at a street-food tent, a gumiho (nine-tailed fox) in a train window,
the mountain spirit with his tiger, the moon rabbit and more. The showcase only says
"도깨비, 구미호, 산신령이 어딘가 숨어 있어요" (the goblin, the nine-tailed fox and the mountain
spirit are hiding somewhere) and "장면을 크게 확대하면 모습을 드러내요" (zoom in close on a scene
and they'll show themselves). They appear only near full resolution, so you never see them at the
default view, and each find goes into a collection book with a hint ladder for the ones you miss.

<figure class="photo">
  <img src="/img/posts/20261210/hunt.jpg" alt="Four hidden creatures at full zoom: a pale moon rabbit pounding a mortar in a cloud, two ink magpies on a roof ridge, a fox-like figure and a woman in a lit train window, and a dark serpent shape under the river surface." width="1212" height="1212" loading="lazy">
  <figcaption>Four of the ten at full zoom: the moon rabbit, the magpies, the gumiho in a train window and the imugi under the river.</figcaption>
</figure>

Each creature is a mask edit into a crop of the painting or a transparent sprite in its ink. The
hard part was not drawing them but making them belong: in blind checks, reviewers were asked
whether each one was painted in or pasted on, and the ones that read as pasted on went back for
another pass.
<!-- HUNT:END -->

## What's still not right

- **The style drifted** from the silk-and-ink master toward cleaner, cooler illustration, evenly
  enough to stay one painting.
- **The deepest zoom is the upscaler's:** texture, not new detail, and blank faces in far crowds.
- **Moving figures are still a little cleaner than the painting** around them at close zoom; the
  restyle narrowed the gap but did not close it.
- **The tour is a guided path.** The camera is locked while it plays, and rotating a phone mid-scene
  refits the view.

## What this opens up

The recipe is short: lay out the whole picture once, repaint it in windows that keep their
neighbours' pixels, check the text, upscale last; then lift what should move with segmentation and
decomposition, and ask for its motion as one transparent sheet. With Nano Banana 3 that is enough
to make one coherent image far beyond a single generation and to bring parts of it to life without
redrawing the rest. Text, style and edges still needed a person watching at every step. [Open the showcase](https://bzantium.github.io/seoul-nano-banana-3/) and follow
Cheese through the day; the code and the checks are in
[the repo](https://github.com/bzantium/seoul-nano-banana-3).

## Further reading

- [Nano Banana 3 brings precise creative control to your images](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
  (Google's launch post)
- [OpenSeadragon](https://openseadragon.github.io/), the deep-zoom viewer library
- [libvips `dzsave`](https://www.libvips.org/API/current/method.Image.dzsave.html), for cutting a
  huge image into deep-zoom tiles
- [Along the River During the Qingming Festival](https://en.wikipedia.org/wiki/Along_the_River_During_the_Qingming_Festival),
  the scroll that inspired this one
