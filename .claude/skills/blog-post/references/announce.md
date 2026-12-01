# Announcing a post

The user posts on LinkedIn themselves. Give the text in one plain code block so it copies cleanly,
and show the exact final text before they post.

## LinkedIn post template

Short: a hook line, two or three sentences, links, thanks, hashtags. First drafts tend to run
long; the example below is the length that works.

```
<Hook: the insight in one line, same idea as the title.>

<What I did, on what (and for which program, #ProgramTag).> <The finding, the model or the claim in one sentence, matching the post's style.> <The headline numbers or the takeaway, and what went upstream if anything.>

Take a look at the full story and the code:
📝 https://bzantium.github.io/posts/<slug>/
💻 https://github.com/bzantium/<repo>

Thanks to <who> for <what>.

#Tag1 #Tag2 #Tag3
```

One published example (an optimization journey; match its length, not its content):

```
Serving an MoE on TPU with TorchTPU: the bottleneck wasn't the experts.

For the #TorchTPUSprint I served Gemma 4 26B-A4B (MoE) on a Cloud TPU v6e-4 with vLLM-TorchTPU. The profiler found half of each decode step in attention over masked positions. Fixing that kernel, switching to INT8 weights and repairing the MTP drafter took throughput from 2,025 to 5,346 tokens/s (2.6x, 5.2x at one request), and four fixes went upstream.

Take a look at the full story and the code:
📝 https://bzantium.github.io/posts/gemma4-moe-tpu/
💻 https://github.com/bzantium/gemma4-moe-tpu

Thanks to the Google team for the TPU credits and for running the sprint.

#TorchTPUSprint #TorchTPU #TPU #vLLM #Gemma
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
