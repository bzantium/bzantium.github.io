---
title: "A Gigapixel Day in Seoul, Painted with Nano Banana 3"
subtitle: "One painting of Seoul from dawn to night, nearly a billion pixels, and a cat named Cheese who steps out of a poster and walks through it."
description: "Nano Banana 3 painted a 0.95-gigapixel Seoul handscroll, then lifted a cat out of it and made her walk. How each step was built, and what it took to fix."
date: 2026-12-09 08:30:00 +0900
image: /img/posts/20261210/cover.jpg
thumb: /img/posts/20261210/thumb.jpg
image_alt: "Evening in the painted Seoul scroll: N Seoul Tower on its hill against a sunset sky that turns to night blue on the right, above a hillside of houses and a busy neon street of food tents and karaoke signs"
tags: [Gemini, Nano Banana, Image Generation]
---
[*A Day in Seoul*](https://bzantium.github.io/demos/seoul-nano-banana-3/) (서울의 하루) is one painting of a whole day in the city, made with Gemini Nano
Banana 3. It reads from left to right like a Korean handscroll: misty peaks and palace roofs at
dawn, a market in the rain, a picnic on the Han River, a neon street at dusk and a moonlit river at
night. It is nearly a billion pixels, and it stays one picture: the light turns from dawn to night
without a break, and once the fixes below were in, no joins show and the repainted signs read at full zoom.

<figure class="photo">
  <img src="/img/posts/20261210/scroll.jpg" alt="The whole painting in one strip, read left to right: misty peaks and the palace at dawn, office towers and a stream in the morning, a rainy market at noon, the Han River in the afternoon, Namsan Tower at sunset and a moonlit river at night." width="3200" height="400" loading="lazy">
  <figcaption>The whole scroll, dawn on the left, night on the right.</figcaption>
</figure>

Near the left end, outside a bakery at dawn, a poster asks for a lost cat named Cheese (치즈). Near
the right end, at night, a girl has found her. In the [showcase](https://bzantium.github.io/demos/seoul-nano-banana-3/),
a deep-zoom viewer that works on a phone, Cheese steps out of that poster and walks through the
day to the girl's arms. The painting never turns into a video: what you watch is the same zoomable
image with a few small actors drawn on top.

I made this during the Gemini API Early Access Program for
[Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/).
I wanted to see how far one picture could go: a city scroll in the spirit of *Along the River
During the Qingming Festival* (청명상하도), dense enough that zooming in keeps paying off, and then
alive enough that you would follow a cat through it. AI panoramas stitched from pieces usually give
themselves away at the seams, and AI animation usually redraws the scene. I directed the build: I
chose the style and the stories, looked at every checkpoint and sent back what was wrong. Coding
agents wrote and ran the pipeline under that direction.

The post follows the build in order: paint the scroll, fix what came out wrong, lift Cheese out of
it, make her move, and hide ten folk-tale creatures in it for readers to find. Each step leans on a
different Nano Banana 3 feature.

> **Start here:** [open the showcase](https://bzantium.github.io/demos/seoul-nano-banana-3/) (it works on a
> phone) and look for four moments.
> - **Dawn at the bakery:** Cheese climbs out of the lost-cat poster and leaves it blank (step 1 of
>   the tour).
> - **A sign at full zoom:** the market boards read 시장분식 and 과일가게, every one repainted by
>   mask and read back letter for letter.
> - **A folk tale in hiding:** the moon rabbit pounding a mortar in a cloud, one of ten creatures that
>   show only when you zoom in close.
> - **Night, at the right end:** Cheese slips behind a bin and a lamp post and comes out at the
>   girl's hand.

## Three ways to spend a day in it

The [showcase](https://bzantium.github.io/demos/seoul-nano-banana-3/) opens with a choice, and each
choice is a different kind of fun.

- **Follow Cheese.** A 12-step tour carries the camera from the bakery at dawn to the girl at
  night. Each step has a short caption, and you can step through at your own pace or let it play
  on its own. On the way Cheese shelters from the rain beside two kids, watches kites over the Han
  River and slips behind bins and lamp posts.
- **Wander and zoom.** Leave the tour and the whole scroll is yours. Zooming keeps paying off:
  eleven small stories hide in the crowds, a heron making off with a gimbap among them. Some scenes
  answer when you look: the yellow balloon slips out of the kids' hands at the bus stop and rises
  out of the picture.
- **Hunt for folk tales.** Ten creatures from Korean folk tales appear only when you zoom in
  close; tap one to collect it. Each find lands with a seal stamp in a collection book, where the ones still missing show
  as shadows with hints.

It runs in a phone browser, in Korean, English, Japanese, Chinese and Spanish.

## Nineteen windows, one painting

A single generation can't hold a billion pixels, so the scroll is built in layers of detail, each
one using a feature of the model:

- **Wide aspect ratios.** One 8:1 master holds the whole day's layout, so every later step only
  adds detail.
- **Mask editing.** The master is cut into 19 overlapping windows, and each is repainted at 2K.
  Before a window is painted, its edge is replaced with the finished neighbour's pixels, and a hard
  mask keeps those pixels as they are, so the two windows already agree where they meet.
- **Upscaling.** Google's launch post describes "options to upscale up to 4K and 8K"; here each
  window goes from 2K to 8K, 4x per side, adding brush and paper texture without moving the layout
  (small lettering is the exception, below). The 8K windows are joined with a short crossfade inside
  their overlap: 87,048 by 10,880 pixels, 0.95 gigapixels.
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

What made a billion-pixel picture fixable is how precise Nano Banana 3's mask edits are: it
repaints only the masked pixels, a single sign or a single figure, and leaves every other pixel of
the window exactly as it was. That mattered, because the first full scroll looked right from a
distance and needed fixes up close. Every fix below is that one tool.
The checks behind each fix are in
[the repo](https://github.com/bzantium/seoul-nano-banana-3#how-it-was-checked).

**Signs that spell nothing, or the wrong thing.** Many boards first came out as letters that spell
nothing, so they were repainted, sign box only, with the exact text in the prompt. Then I noticed
the palace gate reading 찻집, "tea house": legible, and wrong. Since then every board is named for
its building: hanja for the palace, trades for the market.

<span class="only-light"><img src="/img/posts/20261210/signs.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs-dark.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." loading="lazy"></span>

**Signs that change in the upscale.** Small lettering could come back from the upscale too sharp or
with a stroke changed. Too-sharp boards were repainted at 2K and their window upscaled again; a
changed stroke was fixed by upscaling just that crop again or, failing that, repainting the board
at 8K and softening it to the brushwork around it. A sign only counted as fixed when a second model, told to transcribe
exactly what it saw, read it back letter for letter.

**Figures that came out weak.** In the busy scenes some people had smeared heads or melted legs. A
people pass went over hundreds of figures, repainting each inside its own small mask and softening it
to match the brushwork around it, with every sign board left pixel for pixel as it was. A figure
that still looked wrong after retries kept its original pixels.

**Signatures that weren't signatures.** The model had scattered scribbles that look like an
artist's mark, on a wall, a bush, a crate. Each was painted out with the background around it.

<figure class="photo">
  <img src="/img/posts/20261210/fixes.jpg" alt="Three before and after pairs from the final scroll: a market vendor with a blank face and a child with no clear body become a smiling vendor and a child walking with a bag; a woman whose legs melt into her shopping bag gets two legs and a skirt; a scribbled A+ on a wooden crate is painted out." width="1200" height="1665" loading="lazy">
  <figcaption>Before (left) and after (right): two figures from the rainy market, and a fake signature on a crate.</figcaption>
</figure>

**Joins.** In a few windows a vertical break first showed where the kept edge met the new
painting; redoing those with both neighbours' edges locked removed it.

## Lifting Cheese out of the poster

To make the painting move, something has to come out of it and leave nothing behind. The showcase
does this as a guided tour, **Cheese's Day** (치즈의 하루): 12 steps from the poster at dawn to the
reunion at night, passing most of the hidden stories on the way. At dawn there
is no painted cat at the bakery, only the poster, so in step 1 Cheese steps out of the poster
drawing itself.

Two features do the lifting. **Segmentation** (the launch post's "isolate anything") returns just
the figure on a transparent background, at its exact position and with its brush edges. **Layer
decomposition** ("split any image into layers") returns the scene with the figure removed, which
becomes the patch under where she stood, so the poster is left blank instead of holding a ghost
cat.

<figure class="photo">
  <video class="anim" data-anim muted loop playsinline preload="none" style="max-width: 340px" poster="/img/posts/20261210/stepout.jpg" aria-label="At the dawn bakery, the cat on the lost-cat poster climbs out, leaving the poster blank, walks along the wooden crates and hops down; the tour bar at the bottom shows step 1."><source src="/img/posts/20261210/stepout.mp4" type="video/mp4"></video>
  <figcaption>Step 1 of Cheese's Day, on a phone: she leaves the poster, walks the crates and hops down.</figcaption>
</figure>

## One request, eight frames

The motion rests on a single request. The cat in the girl's arms at night is painted into the
scroll, so I gave Nano Banana 3 that cat as the style reference and the poster drawing as Cheese's
look, and asked for a sprite sheet of her walking: eight frames of one walk cycle in a 4 by 2 grid,
side view, on a transparent background. All eight frames came back in that one answer, ready to
slice.

<figure class="photo">
  <img src="/img/posts/20261210/sheet.jpg" alt="Eight frames of an orange-and-white tabby cat walking to the right, in a clean 4 by 2 grid on a transparent background shown as a checkerboard; the cat is the same size and markings in every frame, drawn with a dark ink outline and flat watercolour washes, and the legs step through one gait cycle." width="1600" height="900" loading="lazy">
  <figcaption>The walk sheet as used; the checkerboard shows the transparent background.</figcaption>
</figure>

It is the same cat in every frame, with heights within about 3% of each other, so the loop doesn't
flicker the way separately generated frames would. The legs step through one gait in order, the
grid is clean, and the background is real alpha with the brush edge kept (the launch post's "make
any background transparent"), so there is no keying and no white fringe. Two things happened after
that request. Code lines the frames up on the paw line before they play. And because the line was
cleaner than the scroll's, a second Nano Banana 3 edit repainted the same sheet in the painting's
ink, keeping the poses and the alpha; that is the version shown above.

Each frame is then drawn at fixed pixel coordinates on the painting. That is the difference from
asking a video model for "the cat walks down the street": a video model would redraw the whole
scene into a clip at one resolution. Here the painting stays exactly as it is, you can still zoom
and pan while she walks, and her whole walk cycle is one small image. The same layer decomposition
gives the outlines of things she should pass behind, a bin, a pole, a rock; their pixels come from
the painting itself, so they are invisible until she walks behind them.

<figure class="photo">
  <video class="anim" data-anim muted loop playsinline preload="none" style="max-width: 340px" poster="/img/posts/20261210/reunion.jpg" aria-label="At night, under a lost-cat poster on a lamp post, Cheese walks behind a bin, the pole and a shopping bag on the pavement and comes out at the hand of a girl crouching to greet her."><source src="/img/posts/20261210/reunion.mp4" type="video/mp4"></video>
  <figcaption>The last step: she passes behind the bin, the pole and the bag on her way to the girl's hand.</figcaption>
</figure>

At some steps Cheese plays a scene (sheltering from the rain beside two kids at a market stall,
watching kites by the river); at others she walks past while the camera frames a story. The
balloon and a delivery rider are lifted out of the painting with segmentation too, the rain is generated on
a transparent background, and the painting returns to its still state when you leave the tour.

Two problems came up on the way:

- **Too crisp, and haloed.** The first Cheese read as a sticker: much sharper than the painting's
  own cat, with a light rim around her and the cut-outs. Besides the restyle, each scene
  now bakes her at the size she is drawn, graded to the light there, with the light fringe cleaned
  off; she now sits close to the painting's sharpness in most scenes, and the light rims are faint at most.
- **Popping in.** A cat that appears out of nowhere breaks the spell, so each walk starts while the
  camera is still travelling, from a spot the previous view can't see.

<!-- HUNT:START -->
## Ten folk-tale creatures, hidden at the deepest zoom

The last layer is a small game. Ten creatures and signs from Korean folk tales are hidden in the
scroll: a dokkaebi (goblin) on a stool at a street-food tent, a gumiho (nine-tailed fox) in a train
window, the mountain spirit with his tiger, the moon rabbit, a pair of magpies, the imugi (a
serpent waiting to become a dragon) under the river, a dragon in the clouds, a turtle, a tiger's
paw tracks and the robe of the heavenly maiden from the woodcutter tale. The showcase's invitation says
"도깨비, 구미호, 산신령이 어딘가 숨어 있어요" (the goblin, the nine-tailed fox and the mountain
spirit are hiding somewhere) and "장면을 크게 확대하면 모습을 드러내요. 보이면 눌러서 찾아요" (zoom in close on a scene
and they'll show themselves; tap one to collect it). They appear only near full resolution, and each find goes into a
collection book, with hints for the ones you miss.

<figure class="photo">
  <img src="/img/posts/20261210/secrets.jpg" alt="Two hidden creatures at full zoom: a pale moon rabbit pounding a mortar in a cloud, and two ink magpies facing each other on a roof ridge at dawn." width="1568" height="792" loading="lazy">
  <figcaption>Two of the ten at full zoom: the moon rabbit and the magpies.</figcaption>
</figure>

Each one is a mask edit into a crop of the painting or a transparent sprite in its ink. The hard
part was making them belong: each went through blind "painted in or pasted on" reviews, three
reviewers per round, and the ones that read as pasted on went back for another pass. Not all
passed: the dokkaebi failed its last rounds, and I kept its first approved version by choice. A few
are still a little crisper than the brushwork around them.
<!-- HUNT:END -->

## What's still not right

- **The style drifted** from the silk-and-ink master toward cleaner, cooler illustration, evenly
  enough to stay one painting.
- **The deepest zoom is the upscaler's:** texture, not new detail, and blank faces in far crowds.
- **Moving figures are still a little cleaner than the painting** around them at close zoom.
- **The tour is a guided path.** The camera is locked while it plays, and rotating a phone mid-scene
  refits the view.

## What this opens up

The recipe is short: lay out the whole picture once, repaint it in windows that keep their
neighbours' pixels, check the text, upscale last; then lift what should move with segmentation and
decomposition, and ask for its motion as one transparent sheet. With Nano Banana 3 that was enough to make one
coherent image far beyond a single generation and to bring parts of it to life without redrawing
the rest. Text, style and edges still needed a person watching at every step.

At the right end of the scroll it is night again. Cheese passes behind the bin, the pole and the
bag and comes out at the girl's hand, in the same painting she stepped out of at dawn. The windows,
masks and walk cycle that got her there are all in
[the repo](https://github.com/bzantium/seoul-nano-banana-3#reproduce), and a rerun paints a
scroll of its own.

## Further reading

- [Nano Banana 3 brings precise creative control to your images](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
  (Google's launch post)
- [OpenSeadragon](https://openseadragon.github.io/), the deep-zoom viewer library
- [libvips `dzsave`](https://www.libvips.org/API/current/method.Image.dzsave.html), for cutting a
  huge image into deep-zoom tiles
- [Along the River During the Qingming Festival](https://en.wikipedia.org/wiki/Along_the_River_During_the_Qingming_Festival),
  the scroll that inspired this one
