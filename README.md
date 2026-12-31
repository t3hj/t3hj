<p align="center"><img src="assets/hero.svg" alt="Tehj Patel — Software Engineer, London" width="68%"></p>

### 👋 Hi, I'm Tehj — I build live products, then prove they work.

**Brunel Computer Science 2:1 · London · Master Instructor (500+ students taught)**

**Open to graduate / junior software roles in London** — full-stack, AI and security-leaning.

[Portfolio](https://t3hj.github.io/portfolio-website/) · [LinkedIn](https://www.linkedin.com/in/tehj-k-patel/) · [Sillage](https://t3hj.github.io/Sillage/) · [FPL Scout](https://t3hj.github.io/FPL-Scout/) · [UCL Fantasy XI](https://t3hj.github.io/Champions-League-Analytics/) · [Email](mailto:tehjpatel@gmail.com)

**Playable:** [Snake](https://t3hj.github.io/portfolio-website/demos/SnakeGame/) · [Rock Paper Scissors](https://t3hj.github.io/portfolio-website/demos/RockPaperScissorsGUI/) · [Sign the guestbook](https://t3hj.github.io/portfolio-website/guestbook.html)

## See it — live demos

| [Sillage](https://t3hj.github.io/Sillage/) — fragrance wardrobe | [FPL Scout](https://t3hj.github.io/FPL-Scout/) — Fantasy Premier League | [UCL Fantasy XI](https://t3hj.github.io/Champions-League-Analytics/) — Champions League |
|---|---|---|
| [![Sillage demo](https://raw.githubusercontent.com/t3hj/Sillage/main/docs/demo.gif)](https://t3hj.github.io/Sillage/) | [![FPL Scout demo](https://raw.githubusercontent.com/t3hj/FPL-Scout/main/docs/demo.gif)](https://t3hj.github.io/FPL-Scout/) | [![UCL Fantasy XI demo](https://raw.githubusercontent.com/t3hj/Champions-League-Analytics/main/docs/demo.gif)](https://t3hj.github.io/Champions-League-Analytics/) |
| 2,098 scents · 579 guides · free | Load your team by entry ID | [Live dashboard](https://t3hj.github.io/Champions-League-Analytics/) · [Repo](https://github.com/t3hj/Champions-League-Analytics) |

**Stack:** Python · TypeScript · React · Node.js · Java · Spring Boot · PostgreSQL/Supabase · Docker · GitHub Actions

> Fragrance wardrobe with 2,098 scents, football analytics, and two GitHub Marketplace tools — every number below is dated and checkable, including the limits.

By day I teach robotics and coding as a Master Instructor — 500+ students, which is where the "explain it plainly, then prove it" habit comes from. The projects below started as my own problems: a fragrance wardrobe I actually use daily, FPL transfers I kept doing in a spreadsheet, and agent work I wanted receipts for.

**Pick your door:** hiring → [portfolio](https://t3hj.github.io/portfolio-website/) + the live table below · developer → [try the proof tools](#try-the-proof-tools) in your own repo · just curious → open [Sillage](https://t3hj.github.io/Sillage/) and search a fragrance you own.

**Now (Dec 2026):** shipping the two Marketplace Actions, growing Sillage's verified bottle-photo coverage, and applying for graduate/junior roles in London.

**30-second tour:** try [Sillage](https://t3hj.github.io/Sillage/) for product depth, [FPL Scout](https://t3hj.github.io/FPL-Scout/) for live data, [UCL Fantasy XI](https://t3hj.github.io/Champions-League-Analytics/) for the Champions League dashboard, or add a Marketplace Action below to your own repo.

## Try the proof tools — quick install

| [agent-receipts](https://github.com/t3hj/agent-receipts) | [repo-shopfront-linter](https://github.com/t3hj/repo-shopfront-linter) |
|---|---|
| [![agent-receipts demo](https://raw.githubusercontent.com/t3hj/agent-receipts/main/docs/demo.gif)](https://github.com/t3hj/agent-receipts) | [![repo-shopfront-linter demo](https://raw.githubusercontent.com/t3hj/repo-shopfront-linter/main/docs/demo.gif)](https://github.com/t3hj/repo-shopfront-linter) |

```yaml
# .github/workflows/proof.yml — add to your repo, open a PR, read the comments
name: Proof
on: pull_request
permissions:
  contents: read
  pull-requests: write
jobs:
  proof:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: t3hj/agent-receipts@v1   # hash-chained receipt: commits, tests, approvals
      - uses: t3hj/repo-shopfront-linter@v1   # README / topics / licence / stale-claim lint
```

Prefer the CLIs? `pip install "git+https://github.com/t3hj/agent-receipts.git"` · `pip install "git+https://github.com/t3hj/repo-shopfront-linter.git"` — both MIT, Python 3.10+, standard library only.

## Start here

| Project | Proof you can check | Honest limit |
|---|---|---|
| [Sillage](https://t3hj.github.io/Sillage/) | 2,098 scents · 206 brands · 579 guides · 134 verified bottle photos (checked 31 Dec 2026) | Static app + Supabase accounts; bottle photos still growing |
| [FPL Scout](https://t3hj.github.io/FPL-Scout/) | Live FPL API data, entry-ID team load, captain/transfer logic | Snapshot fallbacks when the FPL API is down, labelled as such |
| [UCL Fantasy XI](https://t3hj.github.io/Champions-League-Analytics/) | [Live dashboard](https://t3hj.github.io/Champions-League-Analytics/) · [repo](https://github.com/t3hj/Champions-League-Analytics) — best XIs in six formations, captain pick, 36 clubs | Projected points, not guarantees; stale injury data labelled on the dashboard |
| [agent-receipts](https://github.com/t3hj/agent-receipts) | [Marketplace](https://github.com/marketplace/actions/verify-agent-receipts) · hash-chained ledger, verify in CI | Proves what was recorded, not that the work was good |
| [repo-shopfront-linter](https://github.com/t3hj/repo-shopfront-linter) | [Marketplace](https://github.com/marketplace/actions/check-repo-shopfront) · README/metadata/stale-claim checks, text/JSON/Markdown output | Lints the shopfront, not the code behind it |
| [sentinel](https://github.com/t3hj/sentinel) | Deterministic 0–100 risk scoring, human-approved simulated remediation, audit trail | Prototype with simulated remediation — no live infrastructure touched |

## Featured projects

| Project | What it is | Stack |
|---|---|---|
| **[Sillage](https://github.com/t3hj/Sillage)** | Fragrance wardrobe: catalogue, weather-aware picks, layering, wear log | JavaScript · Supabase |
| **[FPL Scout](https://github.com/t3hj/FPL-Scout)** | FPL dashboard: form, fixtures, value, transfers, captain picks | Python · TypeScript |
| **[Champions League Analytics](https://github.com/t3hj/Champions-League-Analytics)** | [Live UCL Fantasy XI dashboard](https://t3hj.github.io/Champions-League-Analytics/): projected points, best XIs, injury-aware rankings | Python · JavaScript |
| **[agent-receipts](https://github.com/t3hj/agent-receipts)** | Tamper-evident proof ledger for coding-agent work | Python · GitHub Action |
| **[repo-shopfront-linter](https://github.com/t3hj/repo-shopfront-linter)** | README/description/topics/licence/social-preview lint | Python · GitHub Action |
| **[sentinel](https://github.com/t3hj/sentinel)** | Security ops prototype: risk scoring, evidence-backed detection, audit trail | TypeScript · React · Supabase |
| **[portfolio-website](https://github.com/t3hj/portfolio-website)** | [Portfolio](https://t3hj.github.io/portfolio-website/) with [playable demos](https://t3hj.github.io/portfolio-website/demos/SnakeGame/) and a [guestbook](https://t3hj.github.io/portfolio-website/guestbook.html) | HTML · CSS · JavaScript |

### Also built

- **Local Lens** — report a local issue from a photo; the form fills in the details and location for you. [Code](https://github.com/t3hj/Local-Lens). The hosted app sleeps when idle, so it can take a moment to wake.
- **RoboThink register** — class register and student progress tracking for my teaching sessions. Private repository, so there is no code link.
- **Digital wardrobe** and **Dot Leader** — a wardrobe app and a menu scanner I am building privately. No public code links while they are private.

**Open source:** 12 merged upstream PRs across other maintainers’ repositories (checked 28 Dec 2026).

## Currently exploring

- **Agent tooling with receipts** — making AI-written code auditable by default, not by trust.
- **Data freshness labelling** — every dashboard number carries its date; stale is shown, not hidden.
- **Teaching as a design constraint** — if a 12-year-old can't follow the explanation, the README isn't done.

## GitHub stats — as of 28 December 2026

_Stats checked 28 December 2026. Cards below update automatically; the dated figures in the tables above were verified on the dates shown._

![Tehj's GitHub stats](https://github-readme-stats.vercel.app/api?username=t3hj&show_icons=true&theme=dark)

![Top languages](https://github-readme-stats.vercel.app/api/top-langs/?username=t3hj&layout=compact&theme=dark)

---

📫 tehjpatel@gmail.com · London · [Portfolio](https://t3hj.github.io/portfolio-website/) · [Guestbook](https://t3hj.github.io/portfolio-website/guestbook.html)
