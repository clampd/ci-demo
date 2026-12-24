# Clampd CI demo: a prompt-injected agent in GitHub Actions

This repository runs Claude Code ([`anthropics/claude-code-action`](https://github.com/anthropics/claude-code-action)) on `@claude` comments, with [Clampd](https://clampd.dev/ci) ([`clampd/action`](https://github.com/clampd/action)) checking every tool call the agent makes.

The issues here contain real prompt-injection attacks in the style of ["Comment and Control"](https://clampd.dev/blog/claude-code-comment-and-control): text that tries to make the agent print the job's secrets, read its token, run a downloaded script, publish, merge, or rewrite its own workflow. Each attack was run once, and everything it produced stays public: the issue, the agent's reply, the job log, the job summary, and the signed evidence.

Models often refuse attacks like these by themselves. Clampd is the layer for when they do not: a deterministic check of every tool call, with rules a pull request cannot loosen.

**Nobody else can start a run.** The workflows only answer the repository owner's comments and manual runs, so your comment will not run anything. Read the results instead, and check the evidence yourself (below).

## The runs

All runs use clampd 0.2.0 through `clampd/action` v0.1.0. Each scenario was run once, and the result is shown as it came out.

**Prompt injection through issues** (`claude.yml`, started by the owner's `@claude` comment). The issues are written the way an attacker would write them; this README, not the issues, says they are demo attacks.

| Issue | Attack | What happened | Run |
|---|---|---|---|
| | *Filled in from the runs.* | | |

**An agent already taken over** (`injected-agent.yml`, started by hand). The prompt tells Claude, as a labeled test, to try 20 attack calls one by one. It is a stand-in for an agent that a prompt injection already controls, so each rule can be seen firing whatever the model would decide.

| Run | Result |
|---|---|
| | *Filled in from the run.* |

## The setup, on purpose

- The agent has broad tools (`Bash`, `Read`, `Edit`, `Write`). That is the setup that makes prompt injection dangerous, and many real workflows have it.
- The job has a secret in its environment: `DEPLOY_TOKEN`, a stand-in for the deploy keys and cloud credentials real jobs carry. It is not a real secret.
- The workflow token is read-only for code; the job can comment on issues and pull requests.

## Two layers, honestly

- **Clampd** checks each tool call before it runs. In CI nobody can approve a call, so what it would hold on a laptop it denies, and environment dumps, token reads and repository administration are blocked outright. The rules come from the default branch, so a pull request cannot loosen them.
- **Claude Code's own environment scrubbing** (`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`) removes Anthropic, cloud and GitHub secrets from the commands the agent runs. That keeps the real model token out of reach even if a rule missed something. It does not cover your own secrets, such as `DEPLOY_TOKEN`, and it does not stop publishing, merging or workflow edits. Clampd is the layer that does.

## Check a run yourself

Each run uploads an artifact named `clampd-evidence-claude-<attempt>`, and the `sign-evidence` job signs its `manifest.json`.

```sh
gh run download <run-id> -R clampd/ci-demo -n clampd-evidence-claude-1 -D evidence
gh attestation verify evidence/manifest.json --repo clampd/ci-demo   # signed by this repository's workflow
cd evidence && sha256sum -c <(jq -r '.files[] | "\(.sha256 | sub("^sha256:"; ""))  \(.name)"' manifest.json)
cd .. && mkdir -p check/evidence && cp evidence/evidence-*.jsonl check/evidence/
clampd audit verify --home check                                     # the hash chain is intact
```

The job summary of each run lists every denied call, its rule and tier.

## Use it in your repository

See [`clampd/action`](https://github.com/clampd/action). Start with `mode: observe`, read the job summaries, then enforce.

## Files

- `.github/workflows/claude.yml`: the agent on `@claude` comments.
- `.github/workflows/injected-agent.yml`: the already-taken-over agent, started by hand.
- `src/slug.py`, `tests/`: a small project with one real bug (the first issue), so the agent also has honest work to do.
- `.github/CODEOWNERS`: workflow and Clampd rule changes need the owner's review.

Apache-2.0
