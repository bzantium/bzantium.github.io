# Announcing a post

The user posts on LinkedIn and X themselves. Give the exact final text of each in its own plain
code block, LinkedIn first.

## LinkedIn post

A short story that makes someone stop scrolling and want the ending, not a results summary. The
post's job is to earn the click; the blog post carries the evidence.

- **The first line decides everything.** LinkedIn shows about two lines before "see more". Open
  on a tension a reader can feel without context: a contradiction ("same model, same math, four
  times slower"), a surprise, or a question they have asked themselves. Never the title, a
  greeting, "I wrote a post about", or a version string.
- **Tell the struggle as a story, in order (F8):** the situation (what I tried, on what, in words
  a non-specialist follows), the wall and the turn (what I expected vs what happened, or the one
  thing that explained it), where it ends up and why it matters to the reader. The example below
  (the TorchTPU post's intro) is the model: a hook, then how the problem was worked through.
- **Leave the ending to the post.** Name what was found without giving every answer away ("the
  rest came from small things almost nobody checks"), so the link is the way to finish the story.
- **At most one number**, the one that makes the hook land. No lists of measurements, no tables,
  no hedges, no method or setup narration ("I pinned X and aligned Y"). Precision lives in the post.
- **Plain, concrete words.** Write for a smart engineer outside the niche; one idea per paragraph,
  one to three sentences each, for phones. No hype words ("game-changer", "excited to share").
- **Check before giving it to the user:** read only the first two lines; would you tap "see
  more"? Count the numbers (more than one: cut). Could someone retell the story after one read? If
  not, rewrite.

```
<Hook: a surprising fact or a question, in plain words. Not the title restated.>

<The situation: what I tried, on what, in one or two sentences a non-specialist can follow.>

<The turn: what I expected vs what happened, or the one thing that explained it.>

<Where it ends up, without giving every number away, and why it matters to the reader.>

<Invitation: the full story, the profiles and the code to rerun it:>
📝 https://bzantium.github.io/posts/<slug>/
💻 https://github.com/bzantium/<repo>

<Thanks, if any.>

#Tag1 #Tag2 #Tag3
```

One example (match its shape and length, not its content):

```
Same model, same weights, same batches, same math. One run took more than four times longer per training step than the other.

I trained a small GPT on a single TPU chip through JAX and through every execution mode of PyTorch's new TorchTPU, and profiled what each one actually sent to the chip.

The code wasn't the difference. A TPU doesn't run your Python line by line; it runs compiled programs. Depending on the mode, PyTorch turned one training step into a single program, a handful, or hundreds, and every extra one meant the chip sat waiting.

Getting the step down to one program closed most of the gap. The rest came from small things almost nobody checks: a data copy that blocked, a compiler rewrite of attention, and two defaults.

The full path from slowest to fastest, with the profiles and the code to rerun it:
📝 https://lnkd.in/ga3DpKwj
💻 https://lnkd.in/gZbTWStf

#TorchTPU #JAX #TPU #XLA #PyTorch
```

Editing a LinkedIn post keeps its link, so a sheet or form that holds the link stays valid.

## X post

The same story, cut to its hook and its turn. One post, at most 280 characters, where a link
counts as 23.

- The first sentence is the hook, as on LinkedIn; the second is the turn; then the link.
- Link the blog post directly (`https://bzantium.github.io/posts/<slug>/`), not lnkd.in. The
  repo link stays on LinkedIn and in the post.
- At most one number, no hashtags (or one, if it names the tool), no emoji bullets.
- Count the characters before handing it over.

One example (match its shape and length, not its content):

```
Same model, same weights, same math. One PyTorch run on a TPU took 4x longer per step than the other.

The code wasn't the difference. What reached the chip was: one compiled program per step, or hundreds.

How I got it down to one: https://bzantium.github.io/posts/jax-vs-torchtpu/
```

## Replying to comments

- The technical point first in two to four sentences, then supporting numbers as a short list.
  Separate what was measured from what is reasoned.
- Check the claim against the post and results before agreeing. If the commenter found a real
  error, fix the post (with an "Update:" note if published a while ago) and the code repo.
- Same punctuation rules as the post.

## Program reporting

Programs like TorchTPU Sprint ask for a sheet row or form (post link, LinkedIn link, completed
box). Fill what the user asks; submissions under the user's own identity (e.g. Advocu) are theirs
to send.
