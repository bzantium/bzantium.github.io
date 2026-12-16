---
title: "Twelve Edits of Christmas: An Album Made with Lyria 4"
subtitle: "Ten songs, an intro and an outro, each finished by editing the take instead of rolling a new one: new lines, sleigh bells, a new verse, a duet and a crowd."
description: "A twelve-track Christmas album made with Lyria 4, every track finished by editing it: fixed lines, genre-fit bells, a new verse, a duet. How each edit was asked."
date: 2026-12-23 09:00:00 +0900
image: /img/posts/20261223/cover.jpg
thumb: /img/posts/20261223/thumb.jpg
image_alt: "A print of a snowy apartment building at night with twelve lit windows, each showing a small Christmas scene: a bell with a red bow, a cat on a sill, a couple in ugly sweaters, a model train, a video call."
tags: [Gemini, Lyria, Music Generation]
---
[*Twelve Edits of Christmas*](https://bzantium.github.io/demos/lyria4-christmas-album/) is a
Christmas album made with Google's music model Lyria 4: ten original songs, an intro and an outro,
about 33 minutes in all. The album page is one print of a snowy apartment building with twelve
windows. Tap a window and it lights up, its song starts, and the window opens into a small moving
scene with the lyrics running underneath.

The genres run from funk pop and Motown soul to pop punk, 1980s synth pop, swing and stomping
country, and every song is about a small Christmas moment: the last one out of the office on
Christmas Eve, a Secret Santa gone wrong, a dinner that burned and a pizza that saved it. Lyria
wrote the lyrics and sang them.

What makes it more than twelve generations is that **no track is a first take**. Text-to-music
models usually hand you a whole song at once, and when one line is wrong the only fix is to roll
again and lose the take you liked. Lyria 4 can edit a song it made: you point at its earlier
answer, say what to change, and it sends back the same song with that part redone, plus a map of
which seconds it remade. Every track on the album went through one to three such edits: lines
rewritten, sleigh bells added, a new verse, a duet voice, a crowd joining the last chorus.

I learned the edit API during early access and made the album on `lyria-4` right after launch. I
directed the album: the genres, the stories and which lines to fix. Coding agents wrote and ran
the pipeline under that direction.

The post follows the build in order, one kind of edit per step, each with a short before and after
you can play.

> **TL;DR: Lyria 4 edits the song it just made, so a whole album can be finished by fixing takes instead of rerolling them**
> - **Fix.** Name the lines or the seconds; Lyria re-sings only those and tells you which seconds it remade.
> - **Add.** Sleigh bells in each genre's own style, a duet voice, a crowd, a new verse, a longer intro.
> - **Turn.** A song into a music box outro, and a bell riff made in code into an overture.
> - [Open the album](https://bzantium.github.io/demos/lyria4-christmas-album/) and light the windows.

## Ten songs from ten prompts

Every song started from one short prompt with a theme, a style (genre, tempo, instruments, the
kind of voice) and a request to write the lyrics. This is the one behind track 2, "Clocking Out":

```text
Theme: the only one left in the office on Christmas Eve, the printer humming, deciding to finally
go home. Style: upbeat funk pop, 112 BPM, slap bass, sleigh bells on the backbeat, brass stabs,
bright female vocal. Write original English lyrics yourself: natural, conversational, specific
little details and a bit of wit, like a great modern pop songwriter; no quotes from or references
to existing Christmas songs or carols. A short, catchy title hook repeated in the chorus. A
complete song of about 3 minutes.
```

Each request took about 35 seconds and came back as a full song of around three minutes with a
song sheet: the title, the sections, a line on how each section is arranged, and the lyrics. One
prompt went out with no theme and no style at all, after a slip in my batch script, and Lyria wrote
"Paper Crowns" on its own: paper crowns and an empty chair at the table. It stayed on the album
as track 9.

The first takes were good songs with a few lines that weren't. "Clocking Out" sang *Deck the halls,
but before* in every chorus, despite the prompt's "no references to existing carols". A verse
line stopped halfway: *'Cause time for the holiday is finally*. Track 7 had *A little bit of
crypto, in my socks you don't even know*. I went through the sheets with an editor agent and made a
list of lines to replace. With most music models that list would mean regenerating the songs.
Here it became the first round of edits.

## Fix a line, keep the take

An edit is one more request on the same conversation: the new request carries the earlier answer's
id (`previous_interaction_id`), and Lyria works on that song. In Python (google-genai 3.9.0, the
Interactions API on `v1beta`, `GEMINI_API_KEY` in the environment):

```python
import base64
from google import genai

client = genai.Client(http_options={"api_version": "v1beta"})
first = client.interactions.create(model="lyria-4", input=open("song_prompt.txt").read())
edit = client.interactions.create(model="lyria-4", input=open("edit_prompt.txt").read(),
                                  previous_interaction_id=first.id)
open("edit.mp3", "wb").write(base64.b64decode(edit.output_audio.data))
print(edit.output_text)  # the song sheet, with the map of what changed
```

For "Clocking Out" the whole edit request was:

```text
Keep this exact song: same melody, arrangement, vocals, key and every other lyric. Change only two
lyric lines and sing each new line on the melody of the line it replaces:
1. In the first Verse, replace "'Cause time for the holiday is finally" with "'Cause the holiday
   is finally here for me".
2. In every Chorus, replace "Deck the halls, but before" with "Shut it down and out the door".
```

Back came the same singer and band, singing the new words on the old melody.

<figure class="clips">
  <div class="clip"><span>Before</span><audio controls preload="none" src="/img/posts/20261223/audio/lines-before.mp3"></audio></div>
  <div class="clip"><span>After</span><audio controls preload="none" src="/img/posts/20261223/audio/lines-after.mp3"></audio></div>
  <figcaption>"Clocking Out", 0:16 to 0:30, before and after the two-line edit.</figcaption>
</figure>

The song sheet that comes with an edited song starts with a map of what Lyria did, which it calls
`chunk_mask`. For this edit it reads `COPY [0:00.0-0:10.1], EDIT [0:10.1-0:27.5], COPY
[0:27.5-0:43.8], EDIT [0:43.8-1:02.8], ...`: four short EDIT spans, one for the verse line and one
for each chorus, and everything else kept (COPY). Each section of the sheet also says what changed
in it ("From [0:22-0:27], update the lyrics while keeping the vocal melody...") or just "No change."
So after each mapped edit I knew where to listen. Most edits that kept their map look like this: a
small part remade, the rest kept.

<span class="only-light"><img src="/img/posts/20261223/edit_maps.png" alt="Seven album edits on one time axis. Two lyric lines in Clocking Out remade four short spans; Pizza Christmas kept its first 2:14 and got 1:26 of new music; Last Train Home got an 18-second new intro with the rest kept; the duet, the singalong, the piano bridge and the brass break each remade one section and kept the rest." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/edit_maps-dark.png" alt="Seven album edits on one time axis. Two lyric lines in Clocking Out remade four short spans; Pizza Christmas kept its first 2:14 and got 1:26 of new music; Last Train Home got an 18-second new intro with the rest kept; the duet, the singalong, the piano bridge and the brass break each remade one section and kept the rest." loading="lazy"></span>

"Kept" means Lyria renders those seconds again rather than pasting the old audio, and they come
back about as close to the original as when you ask it to return the song unchanged. Before the
album I tried the same two-line request six times on a test song during early access: each time
the map came back the same and both new lines were sung. The measurements are in
[the repo](https://github.com/bzantium/lyria4-christmas-album).

The map tells you where to listen, not what you'll hear. In "Clocking Out" the sheet showed the new verse line in full, but the singer dropped "here". One more edit ("make sure
the line is sung in full and clearly") fixed it, and a third, placed by the clock ("From 3:12 to
3:29, in the Outro, replace..."), changed a line in the outro. Three edits, one take.

## Christmas in every genre

I wanted every song to sound like Christmas in its own genre, so each one got a Christmas sound
that fits it, added by an edit:

- **Funk pop** ("Clocking Out"): off-beat sleigh bells and a glockenspiel on the horn hook.
- **Motown soul** ("Ugly Sweater"): sleigh bells on every beat and tubular chimes on the big chorus hits.
- **Pop punk** ("Secret Santa"): hard sleigh bells in the intro and choruses.
- **1980s synth pop** ("Last Train Home"): FM bells and sleigh bells.
- **Dreamy indie pop** ("Falling Snow"): celesta, a wordless choir and distant sleigh bells.
- **Bedroom pop** ("Three AM Tape"): a soft music box doubling the melody.
- **Swing** ("Pizza Christmas"): sleigh bells on the swing off-beats.

The requests read like a note to a session player: "From 0:00 to 1:07 only (the Intro, first
Verse, Pre-Chorus and first Chorus), add sleigh bells on the swing off-beats."

<figure class="clips">
  <div class="clip"><span>Before</span><audio controls preload="none" src="/img/posts/20261223/audio/bells-before.mp3"></audio></div>
  <div class="clip"><span>After</span><audio controls preload="none" src="/img/posts/20261223/audio/bells-after.mp3"></audio></div>
  <figcaption>"Pizza Christmas", the first 15 seconds, before and after the swing sleigh bells.</figcaption>
</figure>

Most of these went onto songs that were already edits (the line fixes came first), and those came
back without a map: Lyria re-rendered the whole song with the new sound woven in, instead of
remaking marked spans. The bells landed, but without a map I couldn't tell what else had moved
except by listening. Bells asked for on a first take came back with their map. That became one of
the habits at the end of this post.

## A longer ending for "Pizza Christmas"

"Pizza Christmas" is a three-minute swing number about a burned dinner and the pizza that saved it.
It got a longer ending: a horn break, one more verse after dinner, and a last big-band chorus. That
took three tries, and each taught me something about how to ask.

The first request asked Lyria to replace the outro with a new verse. The song came back the same
length with an ad-lib outro, and no new verse. The second asked for two lyric fixes and the new
ending in one request; its map marked the whole song GENERATE, a different recording from start to
finish. The third asked for one thing only, and said how long the song could get:

```text
Keep this song exactly as it is up to the end of the Bridge; nothing before the end of the Bridge
changes. Re-make everything after the Bridge. The song may run longer than three minutes, about
3:40 in total. After the Bridge: 1. A short horn break with sleigh bells. 2. A new sung verse,
same swing groove, with exactly these words: ... 3. The Chorus once more, sung, with a big key
change up a whole step, full horn section and sleigh bells. 4. A short brassy big-band ending on a
held chord.
```

The map came back as `COPY [0:00.0-2:14.3], GENERATE [2:14.3-3:40.0]`: the first 2:14 kept, 1:26
of new music after it, and the song now runs 3:40 with the new verse in it. The one thing that didn't come through is the key change: the sheet says the last chorus goes up a whole
step, but a pitch check of the audio finds it in the same key as the rest. The lyric fixes went in
as their own edit afterwards, placed by seconds.

<figure class="clips">
  <div class="clip"><span>3:00</span><audio controls preload="none" src="/img/posts/20261223/audio/keychange.mp3"></audio></div>
  <figcaption>"Pizza Christmas", the end of the new verse ("She said, best dinner ever") into the last chorus.</figcaption>
</figure>

## A new intro, a duet and a singalong

"Last Train Home" is 1980s synth pop about running for the last train on Christmas Eve, and it
wanted to open in the station. My first request added a 12-second intro before 0:00: train
sounds, a station chime, then the song. The map was right (`GENERATE [0:00.0-0:12.0]` followed by
the whole original as COPY), but the join wasn't: the new intro faded to near silence just before
the song came in. I tried two more wordings of the same prepend, then asked instead to re-make the
song's own intro, "up to the first sung line, and make it longer". That map reads
`GENERATE [0:00.0-0:18.0], COPY [0:18.0-3:10.2](<=src[0:07.2-2:59.4])`: Lyria wrote 18 new
seconds, picked the original up from its 0:07 mark, and even said so in the map. The station
sound now turns into the arpeggio with no gap.

<figure class="clips">
  <div class="clip"><span>Prepend</span><audio controls preload="none" src="/img/posts/20261223/audio/intro-prepend.mp3"></audio></div>
  <div class="clip"><span>Re-made</span><audio controls preload="none" src="/img/posts/20261223/audio/intro-remake.mp3"></audio></div>
  <figcaption>"Last Train Home": the prepended intro (listen around 0:11), and the re-made one.</figcaption>
</figure>

New voices went in like this too. "Ugly Sweater", a Motown song about meeting someone at an ugly
sweater party, got a female soul singer who answers the lead in the bridge and the last chorus and
joins him on the final line. The map remade 1:51 to 2:22 and kept the rest. "Lit For Christmas", a
country song about a Christmas lights war between neighbors, got its last chorus re-made as a
singalong: a whole street of neighbors stomping, clapping and whooping, from 2:21 to the end.

<figure class="clips">
  <div class="clip"><span>Duet</span><audio controls preload="none" src="/img/posts/20261223/audio/duet.mp3"></audio></div>
  <div class="clip"><span>Singalong</span><audio controls preload="none" src="/img/posts/20261223/audio/singalong.mp3"></audio></div>
  <figcaption>The new duet voice in "Ugly Sweater" (from 1:51) and the neighbors joining "Lit For Christmas" (from 2:21).</figcaption>
</figure>

Two more edits changed one section each: the guitar break in "Secret Santa" became a brass
section, and the bridge of "Falling Snow" dropped to piano and voice. One went the other way on
purpose: "Christmas On Screen" started as a slow R&B ballad, and a request with no place in it,
"re-arrange this same song as an upbeat UK garage remix", came back as a new recording with the
same lyrics and tune. With no place named there is no map, and for a remix that's what you want.

## A bell riff and a music box

The album opens and closes with two pieces that aren't songs.

The intro, "Holiday Bells", started outside Lyria: a short bell riff made in code, uploaded with
the request "arrange a one-minute instrumental Christmas pop overture around this bell riff". Lyria
kept the riff and built strings, sleigh bells and a warm bass around it. Two more edits re-made
everything after the riff as a bigger build, then re-made just the first 16 seconds so the bells
never sound bare. That last request, "Re-make only 0:00 to 0:16 and keep everything after 0:16
completely unchanged", came back with exactly `GENERATE [0:00.0-0:16.0]` and the rest as COPY.
Two short cuts at bar lines tightened it to 1:09, and it runs straight into track 2.

The outro comes from track 8, "Three AM Tape", a whispery bedroom pop song about wrapping presents
at 3 a.m. One request turned it into a music box: "Make the instrumental version of this exact
song: same arrangement, tempo, key and structure, no vocals at all; the music box carries the vocal
melody." Cut down to 1:10, it closes the night.

<figure class="clips">
  <div class="clip"><span>Outro</span><audio controls preload="none" src="/img/posts/20261223/audio/musicbox.mp3"></audio></div>
  <figcaption>"Outro: Three AM Tape", the melody of track 8 on a music box.</figcaption>
</figure>

## Five habits for edits that land

These five habits came from the edits that didn't land the first time:

**Name the place.** Give the seconds ("From 0:00 to 1:07 only") or the sections ("in every
Chorus", "only the Bridge"), and say what stays ("Keep this exact song: same melody, arrangement,
vocals, key and every other lyric"). Then Lyria returns a map, and the map lines up with what you
named: "Re-make only 0:00 to 0:16" came back as GENERATE 0:00 to 0:16 and COPY after.

**One change per request.** Two lyric fixes plus a new ending in one request came back as a whole
new recording; the new ending alone came back as "first 2:14 kept, the rest new". Split the work
and chain the edits, each on the previous answer.

**Add new layers to a fresh take.** Sleigh bells, chimes or a music box asked for on a first take
came back with a map. The same kind of request on a song that was already an edit mostly came back
without one, the whole song lightly re-rendered. If you want to know exactly what a layer touched,
add it early.

**Re-make the intro, don't prepend.** Adding seconds before 0:00 gave a gap at the join. Asking
Lyria to re-make the song's own intro, longer, gave a new opening that flows into the old song.

**Master the album.** The songs come out loud, around -14 LUFS, with peaks at or just over full
scale. A short [ffmpeg](https://ffmpeg.org/ffmpeg-filters.html#ebur128) pass measured each track,
set quiet songs a little lower than loud ones, and kept every peak at or below -1.5 dBTP, so the
album plays at one level from window to window.

## The album page

The [album page](https://bzantium.github.io/demos/lyria4-christmas-album/) is built with two more
Gemini models.
[Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
drew the building as a three-ink print, in a closed and an open version that line up, so each
window can light up on its own, plus a scene for every song, with a ginger cat that keeps turning
up. Gemini Omni Flash turned each scene into a short, silent loop. It kept adding a slow push-in
even when asked for a still camera, so a local script measured the zoom and took it back out to make the loops seamless.
The lyrics under each scene are timed from Gemini transcripts of the songs.

<figure class="photo">
  <video class="anim" data-anim muted loop playsinline preload="none" style="max-width: 640px" poster="/demos/lyria4-christmas-album/img/scene-05.jpg" aria-label="A print-style night scene for Last Train Home: on a snowy elevated platform a man in a red scarf steps into a lit train with open doors, a ginger cat watches from a bench, and snow falls past a street lamp."><source src="/demos/lyria4-christmas-album/video/05.mp4" type="video/mp4"></video>
  <figcaption>Window 5, "Last Train Home", as it plays on the page.</figcaption>
</figure>

Play the album from the top and it walks from window to window; when all twelve are lit, the
building wishes you a merry Christmas. It works on a phone.

## What's still not right

- **Kept is close, not identical.** COPY spans are rendered again, so they are near the original,
  not the same samples.
- **The sheet is a guide, not a check.** It showed a line the singer then half-dropped, and it
  says the last chorus of "Pizza Christmas" goes up a whole step, which a pitch check of the audio
  doesn't find. Every edit still needs a listen.
- **Layers on later takes skip the map.** The bells on most tracks went on after the line fixes,
  so for those I know what changed by ear, not from a map.

## What this opens up

The recipe is short: generate a take you like, then fix it in place, one change per request,
naming where, adding layers early and re-making rather than prepending. With Lyria 4 that was
enough to finish ten songs, an intro and an outro without starting any of them over, for
under five dollars of calls at USD 0.10 a song. A song stops being a lottery ticket and becomes
something you keep working on, the way a producer works on a mix. An app could let a listener
rewrite a chorus for a friend's name, or add a duet voice to a song they made yesterday.
[Open the album](https://bzantium.github.io/demos/lyria4-christmas-album/) and light the windows.
The code and every request are in [the repo](https://github.com/bzantium/lyria4-christmas-album).

## Further reading

- [Music generation with the Gemini API](https://ai.google.dev/gemini-api/docs/music-generation)
- [Nano Banana 3 brings precise creative control to your images](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/) (Google's launch post)
- [EBU R 128](https://en.wikipedia.org/wiki/EBU_R_128), the loudness standard behind the LUFS numbers
- [A Gigapixel Day in Seoul](/posts/seoul-nano-banana-3/), the last showcase on this blog, made with Nano Banana 3
