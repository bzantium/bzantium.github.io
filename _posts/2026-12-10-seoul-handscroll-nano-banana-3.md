---
title: "Too Big to Paint at Once: A Gigapixel Seoul Handscroll with Nano Banana 3"
subtitle: "Paint the layout once, then refine it in overlapping windows that keep their neighbours' edges: a whole day in Seoul you can zoom down to a single poster."
description: "One 8:1 master, 19 mask-chained windows and a 4x upscale made a 0.95-gigapixel Seoul handscroll with no visible seams. What worked, what broke, what's still open."
date: 2026-12-10 09:00:00 +0900
image: /img/posts/20261210/cover.jpg
thumb: /img/posts/20261210/thumb.jpg
image_alt: "Evening in the painted Seoul scroll: N Seoul Tower on its hill against a sunset sky that turns to night blue on the right, above a hillside of houses and a busy neon street of food tents and karaoke signs"
tags: [Gemini, Nano Banana, Image Generation]
---
*A Day in Seoul* (서울의 하루) is one painting of a whole day in the city, read from left to right
like a Korean handscroll: misty peaks and palace roofs at dawn on the left, a moonlit river at
night on the right, and in between a market in the rain, a picnic on the Han River and a neon
street at dusk. It is 87,048 pixels wide and 10,880 tall, about 0.95 billion pixels, so a screen
only ever shows a slice of it. You can open it in [the deep-zoom viewer](https://bzantium.github.io/seoul-nano-banana-3/) and go from the
whole day down to one corner of one street. Near the left end, outside a bakery at dawn, there is
a poster for a lost cat named Cheese (치즈), and the baker has left out a saucer of milk. Near the
right end, under a street lamp at night, a girl has found him.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/zoom.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's wall where a lost-cat poster for Cheese hangs beside a saucer of milk." width="1800" height="1260" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/zoom-dark.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's wall where a lost-cat poster for Cheese hangs beside a saucer of milk." width="1800" height="1260" loading="lazy"></span></figure>

I wanted something very complex and artistic: a city scroll in the spirit of 「청명상하도」
(*Along the River During the Qingming Festival*), dense enough that zooming in keeps paying off.
No image model paints a billion pixels in one go, and AI panoramas stitched from pieces usually
give themselves away at the seams or fall apart when you zoom. So the question was whether
Nano Banana 3 could build one picture far larger than any single generation and keep it coherent
from the full width down to a single sign.

I directed the build: I chose the style and the stories, looked at every checkpoint and sent back
what was wrong. Coding agents wrote and ran the pipeline under that direction. This post covers how
the scroll was made, what to look for when you zoom in, what broke and how each problem was fixed,
and what still isn't right.

> **TL;DR: a large, coherent image from a model that paints a few megapixels at a time**
> - **Paint the layout once.** One 8:1 master fixes where everything goes; nothing after it moves
>   a building.
> - **Refine in overlapping windows with a hard mask.** Each window starts from its finished
>   neighbour's edge, and the mask keeps those pixels untouched, so the windows already agree
>   where they overlap.
> - **Fix text where it breaks.** The garbled signs came from the window pass, not the upscale, so
>   they were repainted at that stage, sign boxes only, named for what each building is, and found
>   by a reader strong enough not to take scribbles for words.
> - **Upscale last.** A 4x upscale keeps the layout and almost all the letters and adds brush and paper
>   texture; a short cross-fade in each overlap and deep-zoom tiles do the rest.

## One master, nineteen windows that hand their edges forward

The first step painted the whole day as one image at an 8:1 aspect ratio, 11,264 by 1,408 pixels.
At that size a person is a few pixels tall, but every district, the river's path and the light
from dawn to night are fixed in one place, once. Of four style candidates, I went with ink and
light colour on aged silk, the one that read most like a real scroll.

<span class="only-light"><img src="/img/posts/20261210/pipeline.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/pipeline-dark.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span>

The detail comes from 19 windows: tall slices of the master, each repainted at 1,530 by 2,720
pixels (the "2K" stage, about twice the master's resolution), overlapping their neighbours. This is
the step that decides whether there will be seams, and it differs from classic outpainting in one
way. Outpainting asks the model to extend an image and hopes the new part matches the old. Here,
before window 5 is painted, its left edge is replaced with the right edge of the finished window 4,
and the rest of the base is the master crop, butted against that strip with a straight cut. The
request carries a hard mask: black where the pixels must stay as they are, white where the model
repaints, including across the cut. The model draws the rest of the window around pixels it is not allowed to touch,
so inside that kept strip the two windows already agree. A seam can only appear at the strip's
inner edge, where the neighbour's pixels end and the model's own painting begins.

Then each window went through a 4x upscale, from 2K to 8K. The upscale kept the layout and added
brush and paper texture, but no new objects. pyvips stitched the 19 windows into one image with a
short feathered cross-fade inside each overlap, which also hides the small differences between two
separately upscaled copies of the same strip. It then cut the result into a deep-zoom image pyramid
(DZI) for an [OpenSeadragon](https://openseadragon.github.io/) viewer, so a phone loads only the
few tiles in view. All in, the scroll took about 160 image calls.

The upscale is why it had to be Nano Banana 3: the previous model, Nano Banana 2.1, has no upscale
task and stops at 4K, and this pipeline needs the 2K to 8K step.

## What to look for when you zoom in

**One light, from dawn to night.** The sky turns from blue dawn to noon, a grey shower drifts over
the market, the river goes gold, Namsan glows red at sunset and the city ends under the moon, all
in one continuous image with no panel edges.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/day.jpg" alt="The whole scroll in two rows: blue dawn over the palace, morning towers along the Cheonggyecheon, a grey rain shower over the noon market, the golden Han River, a red sunset behind Namsan Tower and a moonlit river at night." width="1800" height="1170" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/day-dark.jpg" alt="The whole scroll in two rows: blue dawn over the palace, morning towers along the Cheonggyecheon, a grey rain shower over the noon market, the golden Han River, a red sunset behind Namsan Tower and a moonlit river at night." width="1800" height="1170" loading="lazy"></span></figure>

**Two threads that cross the day.** The scroll hides eleven small stories; four of them form two
threads that run from one end of the day to the other. A yellow balloon slips away at a morning bus stop and turns up caught on N Seoul Tower's
antenna at sunset; the lost-cat poster at the dawn bakery pays off at night, when a girl crouches on
the pavement hugging Cheese under another poster for him, taped to a pole.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/threads.jpg" alt="The full scroll with four boxes, and the four scenes: at dawn a lost-cat poster for Cheese outside the bakery, at night a girl crouching with Cheese under the same poster; in the morning a yellow balloon slipping away at a bus stop, at sunset the balloon caught on N Seoul Tower's antenna." width="1800" height="2000" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/threads-dark.jpg" alt="The full scroll with four boxes, and the four scenes: at dawn a lost-cat poster for Cheese outside the bakery, at night a girl crouching with Cheese under the same poster; in the morning a yellow balloon slipping away at a bus stop, at sunset the balloon caught on N Seoul Tower's antenna." width="1800" height="2000" loading="lazy"></span></figure>

The other seven are single moments: a heron snatching an office worker's gimbap on the
Cheonggyecheon stepping stones, a rider racing a rain cloud, two kids sharing one hotteok under an
awning, a dog stealing a fried-chicken drumstick at a picnic, a rooftop proposal watched by a cat,
a grandmother handing the last bowl of tteokbokki to a tired student, and a night-shift clerk asleep
over a textbook. The viewer can fly to each one and show a one-line caption.

**Signs you can read.** Close up, the palace gate carries its real name board and the market's
boards say what each stall sells.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/signs8k.jpg" alt="Two close-ups from the final scroll: Gwanghwamun's dark name board with 光化門 in gold, and two market boards that read 시장분식 (market snack bar) and 과일가게 (fruit shop) over awnings wet with rain." width="1800" height="800" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs8k-dark.jpg" alt="Two close-ups from the final scroll: Gwanghwamun's dark name board with 光化門 in gold, and two market boards that read 시장분식 (market snack bar) and 과일가게 (fruit shop) over awnings wet with rain." width="1800" height="800" loading="lazy"></span></figure>

**No joins to find.** Nineteen windows meet at eighteen boundaries, and in the final scroll none
of them shows by eye.

**A gigapixel under your thumb.** On a phone the painting fills the screen's height and rolls
sideways like a real scroll, and a story's caption sits under the scene without covering it.

<figure class="photo">
  <img src="/img/posts/20261210/phone.jpg" alt="Three phone screenshots of the viewer: the opening at dawn with the painting filling the screen's height, the lost-cat story framed above its full English caption with previous and next buttons beneath it, and the menu sheet with five languages and the list of stories." width="1724" height="1182" loading="lazy">
  <figcaption>The viewer on a phone: the opening at dawn, a story framed above its full caption, and the menu with languages and stories.</figcaption>
</figure>

## What broke, and how each was fixed

From far away the first full scroll looked right. Up close, it had problems, and each needed its
own fix.

**Seams in four windows.** The model is supposed to repaint across the straight cut between the
kept strip and the master crop. In windows 1, 2, 7 and 8 it left the area next to the strip almost
as it was, so the cut survived as a vertical line. A mountain ridge, a building and a crate broke
along it; a rainy sky changed tone there.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/seams.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/seams-dark.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span></figure>

Redoing a window the obvious way would have forced a redo of every window to its right, since each
one starts from its left neighbour. Instead, the four windows were repainted with two-sided masks:
both the left strip and the right strip came from the finished neighbours and stayed fixed, so only
the middle changed and nothing else in the chain had to move. The problem showed up while the
windows were still being painted, so the rest of the run changed too: from window 9 on, the neighbour's
pixels just past the kept strip, which the model repaints anyway, are blended into the master crop
instead of cut against it, so there is no hard line left for the model to preserve.

**Garbled Hangul signs.** When I looked at the scroll at full size, the shop signs were garbled:
letters that look like Hangul but spell nothing. The upscaler was not the cause. The 2K windows
already had the broken letters, and so did parts of the master; the 4x upscale just kept whatever
letters it was given, so fixing the 8K images alone would have been pointless. The fix went in at
2K: a vision model read every sign and flagged the broken ones, then a masked edit repainted only
the sign boxes, with the exact text in the prompt. A read-back checked each new sign and the
failures were retried. Each fixed patch was upscaled and pasted into the 8K windows that cover it.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/signs.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1300" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/signs-dark.jpg" alt="Two before and after pairs: market boards that read as nonsense become the names of their trades (시장분식, 과일가게, 왕만두), and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1300" loading="lazy"></span></figure>

That first pass used a small, cheap vision model, and it was too generous. When I checked the
rainy market on my phone, it was still full of nonsense boards. The cheap reader had read some
scribbles as plausible words, so it marked them valid and nothing ever repainted them, and it
missed most boards under about 40 pixels. A second sweep used a stronger model on small
overlapping tiles of every window, shown at twice their size, and I checked its marked-up overviews
by eye. It found far more: in the end about 110 boards were repainted, 13 of them too small for
honest lettering, so they became plain boards or simple pictograms instead of fake text.

The first pass also picked short, plausible shop names without asking what each building was. Gwanghwamun, the
main gate of the palace, came out with a crisp, perfectly legible sign that said 찻집: "tea house".
From then on every sign was named for its context: the palace gates and the main hall got name
boards in Chinese characters like the real ones, the road got its painted words, and market stalls
got the name of what they sell. One last catch came from the upscaler after all: on the small hall
board, it embellished 勤 into 勳, a different character. That board was repainted directly at 8K
scale and pasted in.

**A convenience store that looked like a real chain.** The master gave the late-night store the
striped sign of a well-known chain. A masked edit of the signboard alone made it a plain indigo
board for 달빛 편의점 (Moonlight Convenience Store), pasted into both windows that cover it.

**Stories that didn't come out as written.** Each story was written into the prompt of the window it
lives in, then checked by cropping its box out of the result. Three missed on the first try: the
hotteok scene, the tteokbokki stall, which had no grandmother, and the poster on the pole at the
night reunion, which read as nonsense. Each was fixed with a small masked edit of just that spot
instead of repainting the window.

**A viewer that fought the phone.** In the first version, tapping a story opened a popup that
covered the very scene it described. It became a slim caption, but on the next look the captions
got cut off in a phone's in-app browser, and the whole thing felt like a desktop page squeezed onto a small screen.
I asked for a full-screen painting that opens at dawn, a time-of-day bar in place of thumbnails and
a caption that shows its full text and stays until I close it; a look at museum handscroll viewers, map apps and platform
guidelines filled in the rest. Three ideas did most of the work: the painting opens at full height
and never gets smaller, so an 8:1 image is never a thin ribbon and sideways is always the way
through; each story is framed above its caption, measured from the caption's real height, so the
text never covers the scene; and between distant stories the view flies out, then in, so you see
where you went. The interface comes in five languages (add `?lang=en`, `ko`, `ja`, `zh-Hans` or `es` to the
link to pick one); the painting stays in Korean, since its signs are part of the city.

## What's still not right

**The style drifted from the master.** The master is ink and light colour on yellowed silk. The 2K
refine pulled it toward a cleaner, cooler illustration with crisper lines and a busier crowd. Every
window was refined the same way, so the scroll still reads as one painting, but it is not quite the
scroll I picked at the start. I haven't fixed this. Next time I would anchor it, for example with a
separate style-reference image in every window's request.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261210/drift.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261210/drift-dark.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span></figure>

**The deepest zoom is the upscaler's.** Every object was placed at the 2K stage, and the 4x upscale
turned each painted pixel into 16; most of the gigapixel comes from that. At the last zoom level you
see brush and paper texture, not new detail, and background crowds turn into loose outlines with
blank faces. The viewer stops at one image pixel per screen pixel for that reason. The stories, the
people in them and the signs pay off one level earlier.

<figure class="photo">
  <img src="/img/posts/20261210/close100.jpg" alt="The noon market crowd at full size: shoppers drawn as loose ink outlines with blank or simplified faces, a few figures blurring into the stalls behind them." width="1400" height="1100" loading="lazy">
  <figcaption>The noon market at one image pixel per screen pixel, the deepest zoom the viewer allows.</figcaption>
</figure>

**The smallest signs say nothing.** Boards too small to hold letters are plain or carry a
pictogram rather than fake text, so the busiest streets have fewer words than a real one would.

**A small stutter on the first pan.** In the first second after the viewer opens, while tiles are
still decoding, the first pan can drop a frame; after that it is smooth.

How the seams and signs were checked (an edge-strength measure across every window boundary, and
the read-back log for every repainted sign) is in [the project's notes](https://github.com/bzantium/seoul-nano-banana-3).

## Paint the layout once, then refine in pieces that keep their edges

What made this work is one rule applied at every step: nothing may move what an earlier step
fixed. The four seams that broke were the places where the model got away with less than full
repainting next to the kept pixels, and the fix was more of the same rule, with both edges held. For
the next image I want larger than one generation, I would start in the same order: layout, masked
windows, upscale.

What the pipeline didn't solve on its own were text and style. The signs had to be found, rewritten
and named for their context, and it took a person looking at a palace gate to see that "tea house"
was legible and still wrong. The style drifted away from the silk master, evenly enough to stay one
painting, but it drifted. Both are where I would put the next round of work.

## Further reading

- [Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
  (Google blog)
- [OpenSeadragon](https://openseadragon.github.io/), the deep-zoom viewer library
- [libvips `dzsave`](https://www.libvips.org/API/current/method.Image.dzsave.html), for cutting a
  huge image into deep-zoom tiles
- [Along the River During the Qingming Festival](https://en.wikipedia.org/wiki/Along_the_River_During_the_Qingming_Festival),
  the scroll that inspired this one
- [Horizontal scrolling and how to make it work](https://www.nngroup.com/articles/horizontal-scrolling/)
  (Nielsen Norman Group)
