# README

The README is the repo's front page: a reader decides in one screen whether the numbers are worth
trusting and how to get them. Detail goes to `docs/`.

## What good companion repos do

| Repo | What to take from it |
|---|---|
| [pytorch-labs/gpt-fast](https://github.com/pytorch-labs/gpt-fast) (companion to the "GPT, Fast" post) | Opens with what it is and what it is not ("NOT intended to be a framework"), links the post for the walkthrough, then benchmark tables with the hardware named and one command per technique. |
| [thinking-machines-lab/batch_invariant_ops](https://github.com/thinking-machines-lab/batch_invariant_ops) (companion to the nondeterminism post) | First line: "A companion library release to <post>". Then overview, install, quick start, and a test that shows the post's claim on your own machine. |
| [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT) | install → quick start → reproducing the headline result → a baselines table → efficiency notes → troubleshooting. A dated notice at the top when the repo is superseded. |
| [KellerJordan/modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt), [karpathy/nanochat](https://github.com/karpathy/nanochat) | Results as a dated table where each row links its log or commit, so every number traces to a run. Rules for what counts, stated next to the table. |
| [deepseek-ai/FlashMLA](https://github.com/deepseek-ai/FlashMLA), [deepseek-ai/DeepEP](https://github.com/deepseek-ai/DeepEP) | A Performance section with the hardware and the exact test or benchmark command behind each number; a short News list for what changed. |
| [Papers with Code ML Code Completeness Checklist](https://medium.com/paperswithcode/ml-code-completeness-checklist-e9127b168501) and its [README template](https://github.com/paperswithcode/releasing-research-code/blob/master/templates/README.md) | The five things the most-starred NeurIPS repos had: dependencies, the run code, evaluation code, models, and a results table with the precise commands that produce it. Became part of the NeurIPS code submission process. |
| [standard-readme spec](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) | Section order (title, short description, install, usage, ..., license) and a short description that fits in one line. |

## Sections, in order

This is what the references converge on, trimmed for a benchmark repo that goes with a post.
`template/README.md` has the skeleton.

1. **Title** that says what and on what ("Gemma 4 MoE on Cloud TPU v6e with vLLM-TorchTPU").
   Optionally one badge for the program, linking to the post.
2. **Two or three sentences:** what was done, the headline result in plain words, and the post
   ("The story is in the blog post"). Say what the repo is not, if a reader might expect a library.
   One more sentence for the program if any.
3. **Results at a glance:** one figure (light and dark), a caption line saying what is plotted and
   on what hardware, and one table of at most five columns with the best values in bold. End with
   how the numbers were taken and a link to `docs/results.md`, where each row names its run.
4. **Reproduce** (always this name, so posts can link `#reproduce`): the hardware and runtime it needs, then one copyable block
   from a fresh machine to the headline number, with a comment on every non-obvious line. Where
   possible, a small test or script that shows the post's main claim on its own.
5. **Layout** (optional, for repos with many folders): a short tree with one line per folder.
6. **Known issues / troubleshooting:** link `docs/known_issues.md`, or a short section.
7. **Development:** how to run the tests and the linter.
8. **Acknowledgments:** the program and credits in one or two sentences ("Google Cloud credits were
   provided for this project."), the projects it builds on, and the upstream PRs. No thanks to
   reviewers or bots.
9. **References:** the post, the main libraries and their docs, models and datasets with links
   (say that weights are not in the repo and follow their own licenses), third-party files and
   their licenses.
10. **License.**

When the repo is later superseded (a newer post, an upstream release that makes the patches
unnecessary), add a dated note at the top, as nanoGPT does, instead of deleting it.

## README rules

- Same style rules as the post: no "·", no em dash, defined terms, numbers with commas.
- Numbers in the README come from `docs/results.md` and match the post.
- Figures: `name.png#gh-light-mode-only` and `name-dark.png#gh-dark-mode-only` with alt text that
  states the finding. Relative paths (`docs/figures/name.png`) work on GitHub; use absolute raw URLs
  only if the README is also shown elsewhere (PyPI, Hugging Face). GitHub also documents the
  `<picture>` element with `media="(prefers-color-scheme: dark)"`
  ([GitHub blog](https://github.blog/developer-skills/github/how-to-make-your-images-in-markdown-on-github-adjust-for-dark-mode-and-light-mode/));
  either works on github.com, and the GitHub mobile apps show the light version.
- Write for someone who arrives from search without reading the post: the first paragraph must make
  sense on its own.
- As short as it can be without leaving a step out.

