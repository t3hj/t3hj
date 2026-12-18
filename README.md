# Tehj Patel — receipts, not claims

London · Brunel Computer Science 2:1 (2026) · Master Instructor, taught 500+ students
[Portfolio](https://t3hj.github.io/portfolio-website/) · [LinkedIn](https://www.linkedin.com/in/tehj-k-patel/) · tehjpatel@gmail.com

Most profiles list skills. This one shows proof, dates it, and labels what is stale.
If a number below cannot be checked, it says so.

![Proof board](assets/proof-board.svg)

## Live right now

| Project | Proof you can check | Honest limit |
|---|---|---|
| [Sillage](https://t3hj.github.io/Sillage/) | 2,098 scents · 206 brands · 579 guides | Only 118 verified bottle photos (5.6%) — coverage is the bottleneck |
| [FPL Scout](https://t3hj.github.io/FPL-Scout/) | Team load via my own Vercel proxy, verified 18 Dec 2026 | Public data source, cached 60s |
| [Champions League Analytics](https://github.com/t3hj/Champions-League-Analytics) | Premier League data fresh | Non-PL injuries stale since 29 Nov 2026, labelled in the app |
| [Agent Receipts](https://github.com/marketplace/actions/verify-agent-receipts) | Marketplace Action, v0.1.0, CI green | Proves a record was not altered — not that claims are true |
| [Repo Shopfront Linter](https://github.com/t3hj/repo-shopfront-linter) | 14/14 tests, dogfood report in repo | Social-preview upload cannot be checked from a checkout |
| [Sentinel](https://github.com/t3hj/sentinel) | Deterministic scoring, evidence per score | Prototype; demo needs sign-in |

![Shopfront scores](assets/shopfront.svg)

<details>
<summary><b>How this profile updates itself</b></summary>

`status.json` is the single source. `scripts/render.py` redraws the proof board
and shopfront scores from it. A scheduled Action reruns the linter on my own
repos and commits only when a score or status actually changes — no daily
noise commits, no contribution-graph farming.

```mermaid
flowchart LR
  A[status.json] --> B[render.py]
  B --> C[proof-board.svg]
  B --> D[shopfront.svg]
  E[Shopfront Linter] --> A
  F[Agent Receipts] --> G[hash-chained record]
```

</details>

<details>
<summary><b>Job search, honestly</b></summary>

500+ applications · 23+ processes progressed · 0 offers yet (17 Dec 2026).
Assessments and interviews are sequenced before bed, deadlines tracked
separately from sitting times. I would rather show the real funnel than a
curated one — the same rule as the stale-data labels above.

</details>

<details>
<summary><b>What I actually build with</b></summary>

Python · TypeScript · React · Node.js · Java · Spring Boot · PostgreSQL /
Supabase · Docker · GitHub Actions. Chosen per project, not listed for keywords.

Outside contributions: four merged upstream pull requests by 17 Dec 2026,
small verified fixes only. I do not trade stars or follows.

</details>

## Try the proof tools

```yaml
- uses: t3hj/agent-receipts@v1
- uses: t3hj/repo-shopfront-linter@v1
```

Found a stale claim on this page? Open an issue — fixing it same day is the point.
