# Before making the repo public

Run this list at the end, before anything goes public (that step waits for the user).

- **No secrets.** `bash scripts/check_secrets.sh` searches every branch's history and the working
  tree, untracked files included, for tokens and keys (Colab runtime tokens, `hf_`, `ghp_`,
  service-account JSON). It runs this:

  ```bash
  P='(token|secret|password|api_key)["'"'"' ]*[:=]|hf_[A-Za-z0-9]{20}|gh[pousr]_[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20}|BEGIN [A-Z ]*PRIVATE KEY|"private_key"|client_email|eyJ[A-Za-z0-9_-]{10,}\.eyJ'
  git log -p --all | grep -inE "$P"
  grep -rinE "$P" --exclude-dir=.git --exclude-dir=.venv .
  ```

  The pattern looks for assignments, not the word "token", so "tokens/s" lines don't bury real hits.
  The last alternative catches JSON Web Tokens by their shape (`eyJ...` header and payload): Colab
  runtime proxy tokens are JWTs and can end up in logs or env files without a variable name. If
  [gitleaks](https://github.com/gitleaks/gitleaks) is installed, also run `gitleaks git .` and
  `gitleaks dir .`. Logs and scratch env files are the usual leak.
- **Say exactly where each hit is.** For every secret, host name or path found, give the commits
  that contain it (`git log --all --oneline -S '<string>'`) and the files, so a history rewrite
  targets the right commits. A token that was ever committed is revoked first, whatever the
  rewrite plan.
- **Report, don't fix.** This check reads and reports. Fixes, branches and history rewrites wait
  for the user's go-ahead.
- **No private provenance.** `results/env.tsv` and the raw JSON carry the platform, never host
  names or local paths (the harness skips `*_HOME`, `*_DIR`, `*_PATH`, cache and credential env
  vars, and replaces paths inside values with `<path>`). Check raw JSON, `env.tsv` and logs
  too: `grep -rn "$HOME" results/ docs/` should find nothing.
- **No large or private files.** Traces, HLO dumps and raw logs stay out of git (`.gitignore`) or
  go in a release asset or a Hugging Face dataset, linked from `docs/results.md`.
- **Move working notes out of the way.** Research notes and plans go in `docs/notes.md` or
  `archive/`, not the root. Remove dead scripts or move them to `archive/` with a one-line README.
- **Third-party files** keep their license header and are listed in References.
- **GitHub "About":** a one-line description, the post URL as the website, and topics (tpu, jax,
  vllm ...).
- **Tag** the commit the post's numbers came from (e.g. `v1.0`), and pin that tag in the post's
  commands if the repo will keep changing.
- Run the README's Reproduce once more from a fresh clone.

