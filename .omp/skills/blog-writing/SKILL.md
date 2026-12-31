---
name: blog-writing
description: "Use when writing, editing, auditing, illustrating, or previewing posts in veschin/blog (Hugo PaperMod, Org-mode .ru.org/.en.org): enforces author voice, ru-formal tables/structure, zero AI typography symbols, zero metatext, self-contained configs, meme visuals, and minimal D2 diagrams. Not for other repos."
---

# blog-writing - Authoring & Auditing Posts in `veschin/blog`

**HARD GATE:**
1. **NEVER rewrite or sanitize the author's voice, intro, jokes, slang, or meme captions.** Keep his exact phrasing, org strikethrough (`+word+`), and Russian IT slang (`зафурычило`, `танцы с бубном`, `затерпеть`).
2. **NEVER invent author thoughts, fake jokes, millennial memes, or dramatic clichés** ("техническая боль", "филиал ада", "превратится в тыкву", "падала в пол", "вставай, мы там все уронили", "а разговоров-то было"). When phrasing a joke or reaction, ask or wait for the author's dictation.
3. **ZERO 2nd-person `"ты"` address in Russian prose** ("открываешь", "удаляешь", "сидишь"). Use 1st-person ("я") or impersonal phrasing ("после открытия...").
4. **ZERO AI typography symbols & ZERO metatext.** Run `fix-unicode` (`ascii` profile via `/home/veschin/work/povodok/src/unicode.ts`) and NEVER write org `---` or `--` in prose (`go-org` converts them to em/en-dash). Never leave `(не трогать)`, internal task/log counts (`haskell=0`), "в этой главе", "в таблице выше", or "В итоге сделали N вещей".
5. **Strict `ru-formal` tables & self-contained code.** One column = one data type and one unit (unit in header, bare numbers in cells; split mixed columns like `Железо` or `Хранилище` into `CPU | RAM, ГБ | Накопитель | Объем, ГБ`). Never duplicate table numbers in prose. Every script/path referenced in a shown config MUST be included in full (or collapsed in `<details>`) and anonymised (zero local IPs, MACs, SSIDs, VPN nodes, or personal dirs).
6. **Verify before showing.** Inspect every meme and D2 diagram visually; run `/home/veschin/work/blog/.omp/skills/blog-writing/scripts/audit-post.py <post.org> --build` to exit `0`; serve live on `http://localhost:1313/` (`hugo server -D`).

Scripts root: `/home/veschin/work/blog/.omp/skills/blog-writing/scripts/`
Project skill: no global reuse mirror (specific to `veschin/blog`).

## Current state (2027-01-01)

| Component | State |
|---|---|
| Repo & stack | `/home/veschin/work/blog` (Hugo `v0.160.1+extended` via Linuxbrew, PaperMod submodule, Org-mode `go-org`, bilingual `.ru.org` + `.en.org`) |
| Sections | `content/linux/`, `content/magnum-opus/`, `content/posts/` (static assets under `static/<section>/<slug>/`) |
| Frontmatter rules | Required: `#+title:`, `#+author:`, `#+date:`, `#+draft:`, `#+summary:`, `#+tags[]:`; **NEVER** `#+description:` or `#+cover:` (broken in `go-org`) |
| Unicode scrubber | `/home/veschin/work/povodok/src/unicode.ts` (`ascii` profile) + `audit-post.py` |
| D2 diagrams | Local `d2-server` (`localhost:3333`) via `skill://d2`; max 5 nodes / 4 edges, minimal labels, zero clutter |

## Workflow (Mandatory Order)

1. **Align by chapter, never dump a 400-line draft blindly.** Show a compact tree or 1 subchapter at a time; let the author dictate his voice, punchlines, and what technical detail actually matters to readers (cut narrow private container internals readers do not have).
2. **Enforce `ru-formal` on every pass:**
   - Tables: split mixed columns (`Название | OS | CPU | RAM, ГБ | Накопитель | Объем, ГБ | Контент`), unit in header, bare numbers in cells, consistent units across rows (no `224,6` vs `0,059` scale gaps), empty cells (not `-`) in text columns of `*Итого*`.
   - Lists: 3+ homogeneous items -> bullet list, never buried in a paragraph.
   - Parentheses: short tech name or acronym only; pull clauses/definitions into normal sentences.
   - Benchmarks: state stand + tool (as a table column, not prose wall) + real measured numbers only; zero repeated numbers in prose.
   - Code blocks: collapse long reproducible configs in `#+begin_export html` `<details>` so the article stays punchy without dropping working code.
3. **Visuals (memes + minimal D2):**
   - Memes: fetch clean images (no watermarks/letterbox bars - crop with `ffmpeg`), save under `static/<section>/<slug>/`, inspect via `read_file`, attach a dry short `#+CAPTION:` (`veschin@desktop`, `lsblk`, `pacman -Qdt`) - never explain the joke.
   - D2 diagrams: read `skill://d2`, keep <= 5 nodes and <= 4 edges so a child understands in 2 seconds, run `d2ctl.sh audit` (`ok: true`) + visual PNG check, export `.svg` to `static/`.
4. **Gate before presenting:**
   - Scrub with `fix-unicode` (`ascii`), run `audit-post.py <file> --build` (exit `0`), start/verify `hugo server -D --bind 127.0.0.1 --port 1313` and verify HTTP `200` on page + every `<img>`.

## Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| Author rejects text as "AI slop" / "невозможно читать" | Dramatic phrasing ("техническая боль", "падала в пол"), fake jokes, millennial memes, or rewriting author's intro | Preserve author's exact dictation; keep transitions plain and direct; wait for author's memes |
| Rendered HTML has em-dashes `--` / en-dashes `--` despite ASCII check | Org `---` / `--` in prose converted by `go-org` | Use single `-` in org prose; caught by `audit-post.py` |
| Table fails `ru-formal` ("уебище") | Mixed `Железо` / `Хранилище` column combining CPU, RAM, GB/MB/TB, or numbers + words (`до 1 588`, `нестабильно`) | Split into atomic homogeneous columns with unit in header and bare numbers in cells |
| Config block references script reader does not have | Pasted `global_prep_cmd = /usr/local/bin/foo.sh` without showing `foo.sh` | Include full anonymised script (in `<details>` if >15 lines) or omit the reference |
| Article bloated with private sysadmin detail | Dumped internal container lists (Radarr/Sonarr/CrowdSec WAL) or "what is left to do" | Keep only ideas any reader can reuse on their own stack; cut internal TODOs |
| Meta description or cover missing after Hugo build | Used `#+description:` or `#+cover:` or `#+ATTR_HTML: :style "..."` | Use `#+summary:`, page bundle/static image, and `:class` only |
| Broken 2nd-person tone ("открываешь", "удаляешь") | Default Russian blog reflex | Rewrite to 1st-person or impersonal; caught by `audit-post.py` |

## Session mistakes

- 2026-12-31: Rewrote author's intro and added "Вся домашняя инфраструктура держится на четырех узлах", duplicated disks as both bullet list and table, and used metaphors ("черепица на крыше", "больно") -> fixed to verbatim intro + single table + plain engineering prose.
- 2026-12-31: Pitched millennial memes ("вставай, мы там все уронили", "а разговоров-то было") and invented what author "knew" about UFW -> never invent author backstory or millennial jokes.
- 2027-01-01: Showed `sunshine.conf` calling `/usr/local/bin/sunshine-hypr-display.sh` without showing the script, left `OPEN_FILES` undefined in snippet, put `Железо` / `Хранилище` mixed columns in homelab table, and left "(не трогать)" metatext -> added hard checks in `audit-post.py`.

## Scripts

| Absolute path | Purpose | Safety |
|---|---|---|
| `/home/veschin/work/blog/.omp/skills/blog-writing/scripts/audit-post.py` | Deterministic JSON audit of `.org` post (AI unicode, `---`/`--`, frontmatter, `"ты"`, metatext, parenthesis-pockets, missing assets/captions, LAN leaks, unshown scripts, optional `--build`) | Read-only |

Self-check before yielding: author voice untouched; zero `"ты"` address; zero AI symbols or `---`/`--`; zero metatext; every table homogeneous with bare numbers; every shown config self-contained and anonymised; every visual inspected; `audit-post.py --build` exited `0`; localhost `:1313` verified `200 OK`.
