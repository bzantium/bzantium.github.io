# Announcing a post

The user posts on LinkedIn themselves. Give the exact final text in one plain code block.

## LinkedIn post

A short story, not a results summary: a hook that makes someone want the answer, the situation,
the turn, and an invitation to read how it ends. At most one number, the one that makes the hook
land; no version strings or lists of measurements. Paragraphs of one to three sentences, for
phones.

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
