---
title: "Too Big to Paint at Once: A Gigapixel Seoul Handscroll with Nano Banana 3"
subtitle: "One master painting, 19 overlapping windows refined with hard masks, a 4x upscale and a deep-zoom viewer: a whole day in Seoul you can zoom down to a single poster."
description: "One 8:1 master, 19 mask-chained windows and a 4x upscale made a 0.95-gigapixel Seoul handscroll with no seams. How it was built, and what broke."
date: 2026-12-09 09:00:00 +0900
image: /img/posts/20261208/cover.jpg
thumb: /img/posts/20261208/thumb.jpg
image_alt: "The whole Seoul scroll, dawn to night, stretched between two wooden rollers on a black ground; a small box near the night end opens into a large round loupe where a girl crouches under a lost-cat poster, hugging her orange cat"
tags: [Gemini, Nano Banana, Image Generation]
---
*A Day in Seoul* (서울의 하루) is one painting of a whole day in the city, read from left to right
like a Korean handscroll: misty peaks and palace roofs at dawn on the left, a moonlit river at
night on the right, and in between a market in the rain, a picnic on the Han River and a neon
street at dusk. It is 87,048 pixels wide and 10,880 tall, about 0.95 billion pixels, so a screen
only ever shows a slice of it. You can open it in [the deep-zoom viewer](VIEWER_URL) and go from the
whole day down to one corner of one street. Near the left end, outside a bakery at dawn, there is
a poster for a lost cat named Cheese (치즈), and the baker has set a saucer of milk under it.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261208/zoom.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's wall where a lost-cat poster for Cheese hangs beside a saucer of milk." width="1800" height="1260" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261208/zoom-dark.jpg" alt="The full 8:1 scroll from dawn to night, a box around the dawn bakery street, and a close-up of that street's wall where a lost-cat poster for Cheese hangs beside a saucer of milk." width="1800" height="1260" loading="lazy"></span></figure>

I wanted something very complex and artistic: a city scroll in the spirit of 「청명상하도」
(*Along the River During the Qingming Festival*), dense enough that zooming in keeps paying off.
No image model paints a billion pixels in one go, and AI panoramas stitched from pieces usually
give themselves away at the seams or fall apart when you zoom. So the question was whether
Nano Banana 3 (`gemini-nano-banana-3`) could build one picture far larger than any single
generation and keep it coherent from the full width down to a single sign.

I directed the build: I chose the style and the stories, looked at every checkpoint and sent back
what was wrong. Coding agents wrote and ran the pipeline under that direction. This post follows
how the scroll was made, the things that went wrong and how each was fixed, and what made it feel
natural to unroll on a phone.

> **TL;DR: a large, coherent image from a model that paints a few megapixels at a time**
> - **Paint the layout once.** One 8:1 master fixes where everything goes; nothing after it moves
>   a building.
> - **Refine in overlapping windows with a hard mask.** Each window starts from its finished
>   neighbour's edge, and the mask keeps those pixels untouched, so there is nothing to blend.
> - **Fix text where it breaks.** The garbled signs came from the 2K refine, not the upscaler, so
>   they were repainted at 2K with masks over the sign boxes only, named for what each building is.
> - **Upscale last.** A 4x upscale keeps the layout and the letters and adds brush and paper
>   texture; a feathered stitch and deep-zoom tiles do the rest.

## One master, nineteen windows that hand their edges forward

The first call painted the whole day as one image at an 8:1 aspect ratio, 11,264 by 1,408 pixels.
At that size a person is a few pixels tall, but every district, the river's path and the light
from dawn to night are fixed in one place, once. I picked this master from four style candidates:
ink and light colour on aged silk, the one that read most like a real scroll.

<span class="only-light"><img src="/img/posts/20261208/pipeline.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261208/pipeline-dark.jpg" alt="Five steps: an 8:1 master painting split into 19 overlapping windows; each window's base carries its finished neighbour's edge, a mask keeps that edge and repaints the rest; then a 4x upscale, a feathered stitch and deep-zoom tiles." loading="lazy"></span>

The detail comes from 19 windows, tall 9:16 slices of the master, each repainted at 1,530 by 2,720
pixels, about twice the master's resolution. Neighbouring windows overlap by 406 pixels. This is
the step that decides whether there will be seams, and it differs from classic outpainting in one
way. Outpainting asks the model to extend an image and hopes the new part matches the old. Here,
before window 5 is painted, its left 406 pixels are replaced with the right edge of the finished
window 4, and the request carries a hard mask: black where the pixels must stay as they are, white
where the model repaints. The model draws the rest of the window around pixels it is not allowed
to touch. When the windows are laid side by side, the overlap holds the same pixels in both, so
there is no seam to hide, only one painting continuing.

Then each window went through a 4x upscale, 2K to 8K, 6,120 by 10,880 pixels. The upscale kept the
layout and added brush and paper texture, but no new objects. pyvips stitched the 19 windows into
one image with a feathered cross-fade inside each overlap, streaming so the whole scroll was never
held in memory, and cut it into a deep-zoom image pyramid (DZI) for an
[OpenSeadragon](https://openseadragon.github.io/) viewer. A phone loads only the few tiles in
view at its zoom level.

Every object in the scroll was placed at the 2K refine, about 59 million painted pixels without the
overlaps. The upscale turned each of them into 16, and that is where most of the gigapixel comes
from. At the deepest zoom you are looking at the upscaler's brushwork on top of a 2K painting, so
the viewer stops zooming at one image pixel per screen pixel. The stories, the people and the signs
pay off one level up. All in, the scroll took about 150 image calls. <!-- FINAL -->

Two of these steps are why it had to be Nano Banana 3. The previous model, Nano Banana 2.1, offers
neither a hard-mask edit nor an 8K upscale, so this pipeline can't run on it.

## Eleven stories hidden in the crowd

A crowd is only rewarding to zoom into if something is happening in it, so the scroll hides eleven
small scenes. The viewer can fly to each one and show a one-line caption. Two of them are threads
that cross the whole day. At a bus stop in the morning, a girl's yellow balloon slips away; it
drifts across the sky of several windows and ends up caught on the antenna of N Seoul Tower at
sunset. The lost-cat poster at the dawn bakery pays off at the far end of the night: under a
street lamp, a girl crouches on the pavement hugging Cheese, with the same poster still taped to
the pole above her.

The others are single moments: a heron snatching an office worker's gimbap on the Cheonggyecheon
stepping stones, a delivery rider racing a rain cloud, two kids sharing one hotteok under an
awning while a stallholder throws plastic over her fruit, a dog running off with a fried-chicken
drumstick at a Han River picnic, a rooftop proposal watched by a cat, a grandmother handing the
last bowl of tteokbokki to a tired student, and a night-shift clerk asleep over a textbook while a
rider eats cup ramen on the curb outside.

Each story was written into the prompt of the window it lives in, and then checked by cropping
its box out of the result. Three didn't come out as written on the first try: the hotteok scene,
the tteokbokki stall, which had no grandmother, and the reunion poster, which read as nonsense.
Each was fixed with a small masked
edit of just that spot, about 1,000 pixels square, instead of repainting the window.

## Four seams, garbled signs and a tea house on a palace gate

From far away the scroll looked right. Up close, four things were wrong, and each needed its own
fix.

**Seams in four windows.** In windows 1, 2, 7 and 8, the model sometimes left the area right next to
the copied strip almost as it was, so the cut between the copied pixels and the master crop
survived as a vertical line. A building changed colour halfway across a wall; a rain shower
stopped at a straight edge.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261208/seams.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261208/seams-dark.jpg" alt="Four window boundaries before and after the redo: on the first try a mountain ridge and a building break along a vertical line, and a cloud and a rainy sky change tone there; redone with both edges kept, the line is gone." width="1800" height="1410" loading="lazy"></span></figure>

Redoing a window the obvious way would have forced a redo of every window to its right, since
each one starts from its left neighbour. Instead, the four windows were repainted with two-sided
masks: both the left strip and the right strip came from the finished neighbours and stayed fixed,
so only the middle changed and nothing else in the chain had to move. The base for every later
window also fades the copied strip into the master crop over its last hundred pixels, so there is
no hard line for the model to preserve in the first place.

**Garbled Hangul signs.** When I looked at the scroll at full size, the shop signs were garbled:
letters that look like Hangul but spell nothing. The upscaler was not the cause. The 2K windows
already had the broken letters, and so did parts of the master; the 4x upscale just kept whatever
letters it was given, so fixing the 8K images alone would have been pointless. The fix
went in at 2K: a vision model read every sign and flagged the broken ones, then a masked edit
repainted only the sign boxes, with the exact text in the prompt. A read-back checked each new
sign, a failure got one retry, and the fixed patch was upscaled and pasted into the 8K windows
that cover it. More than a hundred boards went through this. <!-- FINAL -->

<figure class="photo"><span class="only-light"><img src="/img/posts/20261208/signs.jpg" alt="Two before and after pairs: market boards that read as nonsense become plain shop names, and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1150" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261208/signs-dark.jpg" alt="Two before and after pairs: market boards that read as nonsense become plain shop names, and a palace gate that the first fix had labeled tea house gets the gate's own name board in Chinese characters." width="1800" height="1150" loading="lazy"></span></figure>

The first round of fixes picked short, plausible shop names for the boards without asking what
each building was. When I looked again, Gwanghwamun, the main gate of the palace, had a crisp,
perfectly legible sign that said 찻집: "tea house". From then on every sign was named for its
context. The palace gates and the main hall got name boards in Chinese characters like the real
ones, market stalls got the name of what they sell, and the road in front of the bus stop got
road markings. Signs under about 20 pixels tall at 2K still come out shaky, and some stay that way.

**A convenience store that looked like a real chain.** The master painted the late-night
convenience store with the orange, green and red stripes of a well-known chain, and the windows
that cover it kept them. A masked edit of the signboard alone turned it into a plain indigo board
for 달빛 편의점 (Moonlight Convenience Store); the same pixels went into both windows, so the fix
couldn't open a seam.

**Style drift.** The master is ink and light colour on yellowed silk. The 2K refine pulled it
toward a cleaner, cooler illustration: crisper lines, more saturated colour, many more people.
The drift is fairly even across the windows, so the scroll still reads as one painting, but it is
not quite the scroll I picked at the start. I didn't fix this one. It is the main limitation of the
result, and the first thing I would anchor next time, for example with the master's crop as a style
reference in every window's request.

<figure class="photo"><span class="only-light"><img src="/img/posts/20261208/drift.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261208/drift-dark.jpg" alt="The noon market in the master is warm and yellowed like old silk; in the final scroll the same scene is cooler, crisper and busier." width="1800" height="840" loading="lazy"></span></figure>

How the seams and signs were checked (an edge-strength measure across every window boundary, and
the read-back log for every repainted sign) is in [the project's notes](REPO_URL).

## Unrolling a scroll on a phone

My first look at the viewer on a phone was not good. Tapping a story opened a popup that covered
the very scene it was describing, captions got cut off, and the whole thing felt like a desktop
page squeezed onto a small screen. The viewer was rebuilt phone first, after a look at how
museum handscroll viewers, map apps and platform guidelines handle the same problems. Five changes
made the biggest difference:

- **Open at dawn, at full height, and never smaller.** An 8:1 image fitted to an upright phone is
  a thin ribbon. The viewer opens at the left edge with the painting filling the screen's height,
  as the University of Chicago's [handscroll viewer](https://scrolls.uchicago.edu/node/265) does,
  and that zoom is also the minimum, so a pinch can never shrink it back to a ribbon. Sideways is
  the way through the day.
- **Frame each story above the caption.** The caption is a slim bar that stays until you close it,
  and the camera fits the story into the space above it, measured from the caption's real height,
  so the text never covers the scene.
- **One bar for time and position.** A dawn-to-night gradient at the bottom shows where you are in
  the day, with a dot for each story. The dots are too close together for a 44-pixel button each,
  so a tap anywhere on the bar snaps to the nearest dot.
- **Fly out, then in.** A jump between distant stories zooms out to the full height, pans, and
  zooms back in, so you see where you went. With reduced motion turned on, it cuts instead.
- **Let each input do its natural thing on desktop.** A mouse wheel zooms at the cursor, a
  trackpad's two-finger scroll pans and its pinch zooms, as in Google Maps, and the story list
  becomes a side panel you can keep open while you pan.

<figure class="photo">
  <img src="/img/posts/20261208/phone.jpg" alt="Three phone screenshots of the viewer: the opening at dawn with the painting filling the screen's height, the lost-cat story framed above an English caption with previous and next buttons, and the menu sheet listing all eleven stories." width="1700" height="1182" loading="lazy">
  <figcaption>The viewer on a phone: the opening at dawn, a story framed above its caption, and the list of stories.</figcaption>
</figure>

The interface is available in five languages: Korean, English, Japanese, Simplified Chinese and
Spanish. The painting itself stays in Korean; its signs are part of the city.

## Fix the layout once, then refine where you look

The scroll worked because each step did one job and never undid the one before. The master
decided the composition, and nothing afterwards was allowed to move it. The hard mask made
continuity a constraint instead of a hope: each window was painted around pixels it could not
change, so the seams that broke were the places where that constraint was weakest, and making it
two-sided fixed them. The upscale came last, where it could add texture without changing a single
decision. That suggests a general way to build images far larger than one generation: fix the
layout once at low resolution, refine in overlapping pieces that hand their edges forward under a
hard mask, then upscale.

What the pipeline didn't solve on its own were the two things a person notices first: text and
style. The signs had to be found, rewritten and named for their context, and it took a person
looking at a palace gate to see that "tea house" was legible and still wrong. The style drifted
away from the silk master, evenly enough to stay one painting, but it drifted. Both are where I
would put the next round of work.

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
