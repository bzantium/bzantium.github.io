---
title: "A Gigapixel Day in Seoul, Painted with Nano Banana 3"
subtitle: "One painting of Seoul from dawn to night, nearly a billion pixels, that stays one picture from the full scroll down to the lettering on a lost-cat poster."
description: "Nano Banana 3 painted a 0.95-gigapixel Seoul handscroll with no visible seams and signs you can read. How it was built, what to zoom in on, and the lessons for getting the most out of it."
date: 2026-12-10 09:00:00 +0900
image: /img/posts/20261210/cover.jpg
thumb: /img/posts/20261210/thumb.jpg
image_alt: "Evening in the painted Seoul scroll: N Seoul Tower on its hill against a sunset sky that turns to night blue on the right, above a hillside of houses and a busy neon street of food tents and karaoke signs"
tags: [Gemini, Nano Banana, Image Generation]
---
Gemini Nano Banana 3 painted a whole day in Seoul as a single picture. *A Day in Seoul* (서울의 하루) reads
from left to right like a Korean handscroll: misty peaks and palace roofs at dawn, a market in the
rain, a picnic on the Han River, a neon street at dusk and a moonlit river at night. It is nearly
a billion pixels, yet it stays one picture: the light turns from dawn to night without a break,
no joins show, and the signs are readable when you zoom all the way in. Near the left end, outside
a bakery at dawn, there is a poster for a lost cat named Cheese (치즈); near the right end, on the pavement
at night, a girl has found him. [Open the showcase](https://bzantium.github.io/seoul-nano-banana-3/),
a deep-zoom viewer you can pan and zoom on a phone, and go looking.

<figure class="photo">
  <img src="/img/posts/20261210/scroll.jpg" alt="The whole painting in one strip, read left to right: misty peaks and the palace at dawn, office towers and a stream in the morning, a rainy market at noon, the Han River in the afternoon, Namsan Tower at sunset and a moonlit river at night." width="3200" height="400" loading="lazy">
  <figcaption>The whole scroll, dawn on the left, night on the right.</figcaption>
</figure>

I had early access to Nano Banana 3 through the Gemini API Early Access Program, and wanted to
see how far a single picture could go: a city scroll in the spirit of *Along the River During the
Qingming Festival* (청명상하도), dense enough that zooming in keeps paying off. AI panoramas stitched from pieces
usually give themselves away at the seams; with Nano Banana 3 this one doesn't. I directed the build: I chose the style and the
stories, looked at every checkpoint and sent back what was wrong. Coding agents wrote and ran the
pipeline under that direction.

> **TL;DR: Nano Banana 3 can build one coherent picture at nearly a gigapixel**
> - **The result.** A Seoul handscroll from dawn to night, 87,048 by 10,880 pixels, with no
>   visible seams and signs you can read up close. [Zoom into the showcase](https://bzantium.github.io/seoul-nano-banana-3/).
> - **How.** One 8:1 master for the layout, 19 windows repainted with their neighbour's edge
>   locked so they join cleanly, then a 2K to 8K upscale for texture.
> - **Lessons.** Fix text before the upscale and name each sign for its building; when a join
>   breaks, redo that window with both edges locked.

## How Nano Banana 3 builds a picture this big

Each step leans on one capability of the model:

- **Wide aspect ratios.** One 8:1 master, 11,264 by 1,408 pixels, holds the whole day's layout,
  so every later step only adds detail.
- **Hard-mask edits.** The master is cut into 19 overlapping windows, each repainted at 1,530 by
  2,720. Before a window is painted, its edge is replaced with the finished neighbour's pixels, and
  a mask keeps those pixels exactly as they are, so the two windows already agree where they meet.
- **2K to 8K upscale.** Each window grows 4x per side, adding brush and paper texture without
  moving anything. The previous model, Nano Banana 2.1, has no upscale task and stops at 4K, and
  this pipeline needs that step.
- **Legible text.** Shop signs in Hangul and palace boards in hanja come out readable, once each
  board is checked and, where needed, repainted.

<span class="only-light"><img src="/img/posts/20261210/pipeline.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/pipeline-dark.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span>

The stitched windows become deep-zoom tiles for an [OpenSeadragon](https://openseadragon.github.io/)
viewer; all in, the scroll took about 160 image calls.

## What to look for when you zoom in

**One light, from dawn to night.** Nano Banana 3 kept the time of day moving across a single
image: blue mist over the palace at dawn, a grey shower over the market at noon, gold on the river
in the afternoon, a red sky behind Namsan at sunset and moonlight on the water at the far end.
Nineteen windows were painted separately, yet the light never jumps where they meet; it simply
keeps going, the way a day does.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/day.jpg" alt="The whole scroll in two rows: blue dawn over the palace, morning towers along the Cheonggyecheon, a grey rain shower over the noon market, the golden Han River, a red sunset behind Namsan Tower and a moonlit river at night." width="1800" height="1170" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/day-dark.jpg" alt="The whole scroll in two rows: blue dawn over the palace, morning towers along the Cheonggyecheon, a grey rain shower over the noon market, the golden Han River, a red sunset behind Namsan Tower and a moonlit river at night." width="1800" height="1170" loading="lazy"></span></figure>

**Hangul and hanja you can read at 8K.** Zoom into the palace and its gate carries its real name,
光化門, in gold on a dark board. In the market every stall is labelled with what it sells:
시장분식 (a snack bar), 과일가게 (a fruit shop). Road paint says 버스정류장 at the bus stop. Text inside
a painting, this small, in two scripts, is where image models usually fail; here it holds up at the
deepest zoom.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/signs8k.jpg" alt="Two close-ups from the final scroll: Gwanghwamun's dark name board with 光化門 in gold, and two market boards that read 시장분식 (market snack bar) and 과일가게 (fruit shop) over awnings wet with rain." width="1800" height="800" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs8k-dark.jpg" alt="Two close-ups from the final scroll: Gwanghwamun's dark name board with 光化門 in gold, and two market boards that read 시장분식 (market snack bar) and 과일가게 (fruit shop) over awnings wet with rain." width="1800" height="800" loading="lazy"></span></figure>

**A rain shower that belongs to the scene.** At noon a shower drifts over the market. Nano Banana 3
painted it into everything under it: rain streaks over the rooftops, steam rising from the food
stalls, wet awnings, umbrellas and scooters in the crowd.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/rain.jpg" alt="The noon market in the rain: grey streaks over the rooftops, steam rising from food stalls, wet striped awnings, scooters and umbrellas, and boards such as 시장분식, 과일가게 and 대박분식." width="1800" height="1320" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/rain-dark.jpg" alt="The noon market in the rain: grey streaks over the rooftops, steam rising from food stalls, wet striped awnings, scooters and umbrellas, and boards such as 시장분식, 과일가게 and 대박분식." width="1800" height="1320" loading="lazy"></span></figure>

**Night, neon and reflections.** At the night end, karaoke signs glow down a street of orange food
tents, and the river carries the lights of the apartments and street lamps across the water while
a train crosses the bridge. It is the same ink-and-colour style as the dawn palace, now lit from
inside.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/night.jpg" alt="Two night scenes: a karaoke street lit by vertical neon signs and orange food tents, and the river with apartment lights and street lamps reflected in the water, a train crossing the bridge." width="1800" height="1080" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/night-dark.jpg" alt="Two night scenes: a karaoke street lit by vertical neon signs and orange food tents, and the river with apartment lights and street lamps reflected in the water, a train crossing the bridge." width="1800" height="1080" loading="lazy"></span></figure>

**Two stories that cross the whole day.** The scroll hides eleven small stories, and four of them
form two threads that run through many windows. A yellow balloon slips away at a morning bus stop
and turns up caught on N Seoul Tower's antenna at sunset. The lost-cat poster at the dawn bakery
pays off at night, when a girl crouches on the pavement hugging Cheese under another poster for
him. The other seven are single moments, from a heron stealing a gimbap to a night-shift clerk
asleep over a textbook, and the showcase can fly to each one.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/threads.jpg" alt="The full scroll with four boxes, and the four scenes: at dawn a lost-cat poster for Cheese outside the bakery, at night a girl crouching with Cheese under another poster on a pole; in the morning a yellow balloon slipping away at a bus stop, at sunset the balloon caught on N Seoul Tower's antenna." width="1800" height="2000" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/threads-dark.jpg" alt="The full scroll with four boxes, and the four scenes: at dawn a lost-cat poster for Cheese outside the bakery, at night a girl crouching with Cheese under another poster on a pole; in the morning a yellow balloon slipping away at a bus stop, at sunset the balloon caught on N Seoul Tower's antenna." width="1800" height="2000" loading="lazy"></span></figure>

**All the way down to a poster.** Start from the whole scroll, a thin ribbon on the screen. Zoom to
the dawn street, then to the bakery, then to the poster leaning on a crate: 고양이를 찾습니다 ("looking
for my cat"), a drawing of Cheese, a phone number. At the other end, the same zoom finds the girl
with Cheese in her arms. Every step is the same image.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/zoom.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's where a lost-cat poster for Cheese leans on a crate beside a saucer of milk." width="1800" height="1260" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/zoom-dark.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's where a lost-cat poster for Cheese leans on a crate beside a saucer of milk." width="1800" height="1260" loading="lazy"></span></figure>

## Getting the most out of it

Building at this scale taught a few practical lessons. The full checks, with numbers, are in
[the project's notes](https://github.com/bzantium/seoul-nano-banana-3/blob/main/docs/checks.md).

**Hold both edges when you redo a window.** In four windows a vertical break showed where the kept
strip met the new painting. Repainting those four with both neighbours' strips locked fixed
them without touching any other window.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/seams.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/seams-dark.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span></figure>

**Check text with a strong reader, and name signs for what the building is.** Many boards first came
out as letters that spell nothing, so about 110 were repainted before the upscale, sign boxes only,
with the exact text in the prompt; a careful reader catches far more than a quick one. Then I
noticed the palace gate reading 찻집, "tea house": legible, and wrong. Since then every board is
named for its building: hanja for the palace, trades for the market.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/signs.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1300" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs-dark.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1300" loading="lazy"></span></figure>

**Smaller fixes.** A sign that looked like a real convenience-store chain was repainted as
달빛 편의점 (Moonlight Convenience Store), and the showcase was rebuilt for phones: the painting
opens at full height, each story sits above a caption with its full text, and the interface comes
in five languages (add `?lang=en`, `ko`, `ja`, `zh-Hans` or `es` to the link).

<figure class="photo">
  <img src="/img/posts/20261210/phone.jpg" alt="Three phone screenshots of the showcase: the opening at dawn with the painting filling the screen's height, the lost-cat story framed above its full English caption with previous and next buttons beneath it, and the menu sheet with five languages and the list of stories." width="1724" height="1182" loading="lazy">
  <figcaption>The showcase on a phone: the opening at dawn, a story framed above its full caption, and the menu with languages and stories.</figcaption>
</figure>

**What's still not right:**

- **The style drifted** from the silk-and-ink master toward cleaner, cooler illustration, evenly
  enough to stay one painting. A style reference in every request is the next thing to try.
- **The deepest zoom is the upscaler's:** texture, not new detail, and blank faces in far crowds.
- **The smallest boards say nothing:** thirteen are plain or carry a pictogram.
- **The first pan can stutter** for a frame while tiles decode.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/drift.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/drift-dark.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span></figure>

## What this opens up

The recipe is short: lay out the whole picture once, repaint it in windows that keep their
neighbours' pixels, check the text, and upscale last. With Nano Banana 3 that is enough to make
one coherent image far beyond a single generation, so murals, illustrated maps, picture-book
spreads and posters at print scale are within reach. Text and style still need a person watching,
but the scale is no longer the hard part. [Open the showcase](https://bzantium.github.io/seoul-nano-banana-3/)
and find Cheese for yourself.

## Further reading

- [Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
  (Google blog)
- [OpenSeadragon](https://openseadragon.github.io/), the deep-zoom viewer library
- [libvips `dzsave`](https://www.libvips.org/API/current/method.Image.dzsave.html), for cutting a
  huge image into deep-zoom tiles
- [Along the River During the Qingming Festival](https://en.wikipedia.org/wiki/Along_the_River_During_the_Qingming_Festival),
  the scroll that inspired this one
