# Announcing a post

The user posts on LinkedIn themselves. Give the text in one plain code block so it copies cleanly,
and show the exact final text before they post.

## LinkedIn post template

Tell it as a short story, not a results summary: a hook that makes someone want the answer, the
situation, the turn (what was surprising), and an invitation to read how it ends. One number at
most, the one that makes the hook land; the rest belong in the post. No version strings, no lists
of measurements, no "X ms per step" chains. Short paragraphs of one to three sentences, so it
reads on a phone.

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

Once both sides got the step down to one program, the gap nearly vanished. What was left came from small things almost nobody checks: a data copy that blocked, a compiler rewrite of attention, and two defaults.

The full path from slowest to fastest, with the profiles and the code to rerun it:
📝 https://lnkd.in/ga3DpKwj
💻 https://lnkd.in/gZbTWStf

#TorchTPU #JAX #TPU #XLA #PyTorch
```

Editing a LinkedIn post keeps its link, so a sheet or form that already holds the link stays valid.

## Replying to comments

- Answer the technical point first, in two to four sentences, then the supporting numbers as a short
  list.
- Separate what was measured from what is reasoned ("I only measured v6e").
- Check the claim against the post and results before agreeing; if the commenter is right about
  something the post gets wrong, fix the post (with an "Update:" note if it was published a while
  ago) and the code repo.
- Same punctuation rules as the post. No "fixed in commit ..." phrasing.

## Program reporting

Programs like TorchTPU Sprint ask for a sheet row or a form (post link, LinkedIn link, completed
box). Fill what the user asks; submissions under the user's own identity (e.g. Advocu) are theirs
to send.
