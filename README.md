![Tehj Patel — Software Engineer, London](assets/hero.svg)

### 👋 Hi, I'm Tehj — I build live products, then prove they work.

**Brunel Computer Science 2:1 · London · Master Instructor (500+ students taught)**
**Open to graduate / junior software roles in London** — full-stack, AI and security-leaning.

[Portfolio](https://t3hj.github.io/portfolio-website/) · [LinkedIn](https://www.linkedin.com/in/tehj-k-patel/) · [Sillage](https://t3hj.github.io/Sillage/) · [FPL Scout](https://t3hj.github.io/FPL-Scout/) · [Email](mailto:tehjpatel@gmail.com)

**Stack:** Python · TypeScript · React · Node.js · Java · Spring Boot · PostgreSQL/Supabase · Docker · GitHub Actions

> Fragrance wardrobe with 2,097 scents (31 Dec 2026), football analytics, and two GitHub Marketplace tools — the numbers below are dated where they can go stale, and checkable, including the limits.

By day I teach robotics and coding as a Master Instructor — 500+ students, which is where the "explain it plainly, then prove it" habit comes from. The projects below started as my own problems: a fragrance wardrobe I actually use daily, FPL transfers I kept doing in a spreadsheet, and agent work I wanted receipts for.

**Pick your door:** hiring → [portfolio](https://t3hj.github.io/portfolio-website/) + the project table below · developer → [try the proof tools](#try-the-proof-tools) in your own repo · just curious → open [Sillage](https://t3hj.github.io/Sillage/) and search a fragrance you own.

**Now:** maintaining the two published Marketplace Actions, growing Sillage's verified bottle-photo coverage, and applying for graduate/junior roles in London.

**30-second tour:** try [Sillage](https://t3hj.github.io/Sillage/) for product depth, [FPL Scout](https://t3hj.github.io/FPL-Scout/) for live data, or add a Marketplace Action below to your own repo.

**Try a proof tool:** install from the Marketplace page, which shows the exact current version line — [Verify Agent Receipts](https://github.com/marketplace/actions/verify-agent-receipts) · [Check Repo Shopfront](https://github.com/marketplace/actions/check-repo-shopfront).

**Something to play with:** [Snake](https://t3hj.github.io/portfolio-website/demos/SnakeGame/) · [Rock Paper Scissors](https://t3hj.github.io/portfolio-website/demos/RockPaperScissorsGUI/) · [leave a doodle in the guestbook](https://t3hj.github.io/portfolio-website/guestbook.html)

## See it — don't take my word for it

| [Sillage](https://t3hj.github.io/Sillage/) — fragrance wardrobe | [FPL Scout](https://t3hj.github.io/FPL-Scout/) — live FPL data | [Champions League Analytics](https://t3hj.github.io/Champions-League-Analytics/) — live dashboard |
|---|---|---|
| [![Sillage live app](assets/demo/sillage.gif)](https://t3hj.github.io/Sillage/) | [![FPL Scout dashboard preview](assets/demo/fpl-scout.gif)](https://t3hj.github.io/FPL-Scout/) | [![Champions League Analytics dashboard preview](assets/demo/ucl-analytics.gif)](https://t3hj.github.io/Champions-League-Analytics/) |
| 2,097 scents across 192 brands · 558 guides on 587 pages (31 Dec 2026) · free | Load your team by entry ID | Freshness labelled in the app, stale included |

![Proof board listing Sillage, FPL Scout, Champions League Analytics, Agent Receipts, Repo Shopfront Linter and Sentinel with their dated proof lines — the same rows are in the table below](assets/proof-board.svg)

## Projects, with their limits

| Project | Proof you can check | Honest limit |
|---|---|---|
| [Sillage](https://t3hj.github.io/Sillage/) — JavaScript PWA | 2,097 scents across 192 brands · 558 guides on 587 pages (31 Dec 2026) | 134 verified bottle photos (31 Dec 2026) — coverage is the bottleneck |
| [FPL Scout](https://t3hj.github.io/FPL-Scout/) | Team load via my own Vercel proxy, last checked 18 Dec 2026 | Public data source, cached 60s |
| [Champions League Analytics](https://t3hj.github.io/Champions-League-Analytics/) ([code](https://github.com/t3hj/Champions-League-Analytics)) | Premier League data, last checked 18 Dec 2026 | Non-PL injuries stale since 29 Nov 2026, labelled in the app |
| [Agent Receipts](https://github.com/marketplace/actions/verify-agent-receipts) | Marketplace Action, v0.1.0 (CI badge below) | Proves a record was not altered — not that claims are true |
| [Repo Shopfront Linter](https://github.com/marketplace/actions/check-repo-shopfront) | Marketplace Action · 27/27 tests, dogfood report in repo | Social-preview upload cannot be checked from a checkout |
| [Sentinel](https://github.com/t3hj/sentinel) | Deterministic scoring, evidence per score | Paused prototype; demo needs sign-in |

![Shopfront self-check scores for agent-receipts, repo-shopfront-linter and portfolio-website, from my own linter](assets/shopfront.svg)

Shopfront scores above are snapshots from my own linter, stamped with the board's updated date — a self-check, not an outside grade. Recheck a repo before quoting its score.

<details>
<summary><b>How this profile updates itself</b></summary>

`status.json` is the single source, updated by hand when a number is
rechecked. `scripts/render.py` redraws the proof board and shopfront
scores from it, and a weekly Action reruns that renderer and commits
only if the boards changed. It does not recheck the numbers itself.

```mermaid
flowchart LR
  A[status.json] --> B[render.py]
  B --> C[proof-board.svg]
  B --> D[shopfront.svg]
  F[Agent Receipts] --> G[hash-chained record]
```

</details>

<details>
<summary><b>What I actually build with</b></summary>

Python · TypeScript · React · Node.js · Java · Spring Boot · PostgreSQL /
Supabase · Docker · GitHub Actions. Chosen per project, not listed for keywords.

Outside contributions: 12 merged upstream pull requests by 31 Dec 2026,
small verified fixes only. I do not trade stars or follows.

</details>

## Try the proof tools

| Agent Receipts — record, verify, tamper fails | Repo Shopfront Linter — 41/100 to 99/100 (checked 31 Dec 2026) |
|---|---|
| ![Agent Receipts demo](assets/demo/agent-receipts.gif) | ![Repo Shopfront Linter demo](assets/demo/shopfront.gif) |

[![Agent Receipts CI](https://github.com/t3hj/agent-receipts/actions/workflows/ci.yml/badge.svg)](https://github.com/t3hj/agent-receipts/actions/workflows/ci.yml)
[![Repo Shopfront Linter CI](https://github.com/t3hj/repo-shopfront-linter/actions/workflows/ci.yml/badge.svg)](https://github.com/t3hj/repo-shopfront-linter/actions/workflows/ci.yml)

Both are live on the GitHub Marketplace, and each listing shows the exact current version line to copy: [Verify Agent Receipts](https://github.com/marketplace/actions/verify-agent-receipts) · [Check Repo Shopfront](https://github.com/marketplace/actions/check-repo-shopfront). If one saves you time, a star on that repo helps the next person find it — no trades, no follow-for-follow.

**Merged upstream, small verified fixes (six of the 12, linked):** [repowise #7534](https://github.com/repowise-dev/repowise/pull/7534) · [Nauro #855](https://github.com/Nauro-AI/nauro/pull/855) · [OpsiMate #1528](https://github.com/OpsiMate/OpsiMate/pull/1528) · [algo-solutions #566](https://github.com/Huerte/algo-solutions/pull/566) · [autoxgb #183](https://github.com/esploro-group/autoxgb/pull/183) · [bondfoundry #134](https://github.com/esploro-group/bondfoundry/pull/134)

Found a stale claim on this page? Open an issue — fixing it same day is the point.
