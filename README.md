# Weights & Measures

A personal two-host podcast built from AI and science discussions on Hacker News, Slashdot, Lemmy and Lobsters,
checked against the evidence.
At zero cost by default:

- **Monday–Saturday:** two 20-minute episodes for the commute, ready by **09:00 and 18:00 IST** (normally about
  two hours earlier), each with one AI story and one science / technology / biology / medicine story.
- **Sunday:** two long magazine episodes (about 45 minutes; shorter if the free daily budget is low), AI in the
  morning and science in the evening. Each has:
  - **What happened next:** updates on stories from the week's episodes.
  - **A deep dive** (about 25 minutes) on the week's most built-up topic, told as the week's story, how it works,
    and a reality check.
  - **The ones that got away:** three of the week's best threads that didn't make a weekday episode.

  The material is gathered all week: each weekday run saves a **dossier** (`dossier.json` in the `show-data`
  release; `reddit-pool` until 17 Dec 2026) with the best comments, sources and Hacker News discussion for every
  tracked topic, plus its best unused threads. The sources only show a day or two of threads, so without it Sunday
  would have only headlines.

Each topic is drafted, fact-checked against its sources by a second model, rewritten, and then **checked again**:
whatever the rewrite left open is corrected turn by turn. The rules: at most one number per sentence; each
specialist term (computer science, biology, medicine, physics) explained once (never the listener's own field:
quality, regulation, manufacturing, engineering); and a **limit on specialist terms per story** - 6, or 4 after
"too technical" votes, 9 after "too basic" (`TERM_CAP`). The terms are counted, not just asked for: abbreviations
and code names are found by pattern, the rest by the checking model, and a script over the limit is rewritten.

**Only the dialogue is voiced.** Some models check their own work out loud. On 17 Dec 2026 a rewrite came back as
the script, about 2,800 words of the model counting words and ticking off rules, then the script again, and all
of it was read aloud: a 52-minute episode. Since then a reply is cut into stretches of dialogue; notes, lists and
labels between them are dropped, only the last version of a script written twice is kept, and a turn is cut where
notes begin. A rewrite more than 1.5 times its target is not used, and a last check before the voices removes any
turn that carries notes, is longer than a person speaks in one go, or repeats an earlier one word for word. The
health bar's Writing row says when any of this happened.

Each story is told on its own terms. At most one remark per story may connect it to quality or regulated work,
as a host's opinion, and nothing is called validated, deterministic or fit for regulated use unless the source
says so.

A story that nothing outside the discussion confirms is web-checked, and if it stays unconfirmed the hosts say so in
the first three turns, not at the end. If the web search could not be run that day, they say that instead
("we could not check beyond our usual sources") and do not claim to have looked.

- **Feed:** `https://npannu7.github.io/daily-briefing/podcast.xml`
- **The game for each episode, and feedback:** `https://npannu7.github.io/daily-briefing/quiz.html`

## How it works

| Workflow | When | What it does |
|---|---|---|
| **Weights and Measures** (`daily_briefing.yml`) | checks every 30 minutes | Makes the edition that is due: reads the discussions, scores them, checks stories against trusted sources, writes the script, voices it and publishes. A check with nothing to do ends in a few seconds. |
| **Check models** (`check_models.yml`) | button, and on every push of model code to a `claude/` branch | One small test of every model, without making an episode (about 25 free requests). The run page shows a table of what works, and the artifact `voice-samples` has one sentence per host from each Fish model. |

**Discussions come from four places**, read at the start of every episode. None needs a key or blocks GitHub:

| Source | What is read | On 17 Dec 2026 |
|---|---|---|
| **Hacker News** | up to 25 AI threads (50+ points, last 36 hours) and 12 science threads (15+ points, last 48 hours), with their top comments | 22 AI, 6 science |
| **Slashdot** | the science section, and the AI and science stories of the front page, with the source each summary links and the best-moderated comments | 9 |
| **Lemmy** | an open network of forum communities: science (lemmy.world, lemmy.ml), health, space, technology, futurology, the local-model community (`sh.itjust.works/localllama`) and artificial intelligence (`LEMMY_COMMUNITIES`), last 36-48 hours | 37 |
| **Lobsters** | a small programmers' link site with careful comment threads: its AI, ML and science tags | 1 |

Threads on the same link are merged into one story, and all of them are scored together. On 17 Dec 2026 they
gave 73 stories, 37 of them about science. If a source is down or returns nothing, the others make the episode
and the health bar says which one was quiet.

**Reddit was removed on 17 Dec 2026.** It was the main source until it refused GitHub's servers (every request
from late November 2026). From then until 16 Dec the episodes were built from Hacker News alone, and only from
its AI threads, so the science half of the show had nothing to choose from. The hourly Reddit collector, the
home-PC collector and `subreddits.txt` are gone; reading Reddit had also cost every episode four minutes of
waiting on refused requests.

### When episodes are made

`due.py` holds the schedule (India time):

| Edition | Started from | Ready by | Not started after |
|---|---|---|---|
| Morning | 06:00 | 09:00 | 13:00 |
| Evening | 15:00 | 18:00 | 23:30 |

An edition is **due** when it has not been published today and the time is inside its window. A weekday
episode takes 25–35 minutes to make, a Sunday one up to an hour.

Why it works this way: GitHub does not start scheduled workflows on time. In October 2026 they started
30–60 minutes late; from 6 November they started **6–10 hours late**. The old rule was "before noon = morning
edition, after = evening", so every late morning run made a second *evening* edition and the real evening run
found it done: one episode a day and no morning show from 6 to 12 November. Now:

- the edition is chosen by what is due and missing, never by the clock alone;
- there is a check every half hour (48 a day instead of 4);
- a check that arrives up to 2.5 hours **before** a start time waits for it instead
  of trusting the next check to arrive in time;
- when a check finds an earlier run already waiting or building, it stops.

Replaying the times at which GitHub actually started runs on 6–12 November (when there were only about eight
starts a day) through these rules, the morning edition would have been ready before 08:00 on six of the seven
days and the evening edition before 16:00 on six of seven. It is not a guarantee: if GitHub starts nothing at all
between 03:30 and 08:00, the morning edition is late.

**For a guarantee, add an outside alarm clock** (five minutes, free). A service such as cron-job.org can call
GitHub at 06:00 and 15:00 IST:

1. On GitHub: Settings → Developer settings → Fine-grained tokens → new token for this repository only, with
   the permission **Actions: Read and write**.
2. In the cron service, two jobs (00:30 and 09:30 UTC) that send
   `POST https://api.github.com/repos/npannu7/daily-briefing/actions/workflows/daily_briefing.yml/dispatches`
   with the headers `Authorization: Bearer <token>` and `Accept: application/vnd.github+json`, and the body
   `{"ref":"main"}`.

The **Run workflow** button does the same by hand: `auto` makes whichever edition is due; choosing `morning` or
`evening` makes that one now.

Each episode is mastered to podcast loudness (−16 LUFS), with the two hosts matched in level, a soft chime
between segments, and chapter markers in the MP3, so podcast apps (and the car's skip buttons) can jump between
stories.

## The play page

`quiz.html` used to be a worksheet: long questions, a recap quiz and a feedback form. It is now a
**three-minute game** for each episode, built from templates:

1. **Bets.** One true-or-false statement per story, with how sure you are (55 / 70 / 85 / 95%). The points
   follow a proper scoring rule: being 95% sure and wrong costs far more than it can win (+13 / -33), so the
   best strategy is to say what you really believe. The stakes are half what they were until 14 Nov 2026, and a
   game's total never goes below zero: one confident miss used to turn a perfect card run into -30. The page
   keeps your **calibration** (when you say 85%, how often are you right?). Bets can be placed before listening; they are kept and settled afterwards. The hosts put the first
   bet to you at the start of the episode.
2. **Cards**, two or three per story, from ten formats:

   | Format | What you do |
   |---|---|
   | `estimate` Gut number | drag a slider to guess a number from the story; scored by how close |
   | `flaw` Spot the flaw | four statements, one wrong: find it |
   | `sequence` Chain of events | put cause and effect in order |
   | `match` Pair them up | match terms to what they do |
   | `duel` Which is bigger? | pick the bigger of two quantities |
   | `clues` Name it | name the concept from as few clues as possible |
   | `call` Your call | a decision in a factory, lab or audit |
   | `quickfire` Quickfire | true or false against an 8-second clock |
   | `lab` Hands on | one of the 17 pictures with sliders below, with a mission |
   | bonus round | the four-question recap quiz, optional |

3. **Settling each story:** the bet's answer, the one line worth keeping, one tap for the show
   (more like it / fine / less of this) and one for the level (too technical / right / too basic). The level is
   asked per story because a vote for the whole episode cannot say which story was the hard one.
4. **The end:** points, streak, words collected, and feedback in ten seconds: stars, depth, pace, voices,
   one-tap comments written for that episode, and a text box.

Cards you got wrong come back two days later as a **rematch**. The page also shows whether today's editions
are out, and **"You said → we did"**: what your last feedback changed.

### Who builds it

| Step | Done by |
|---|---|
| The templates: card formats, pictures, themes, scoring, the page | written and tested once (`ROUNDS`, `TEMPLATES`, `THEMES` in `generate_briefing.py`; one renderer each in `quiz.html`) |
| Choosing the session theme (Audit day, The evidence exchange, On the bench, Case file), the picture, and which card formats suit each story | the **decision model** (Perplexity Decider, free): one choice and a probability per format, then ranked here with a penalty for formats used recently |
| Writing the bet and the cards for each story | the **writing model**, to hard word limits ("a pub-quiz host, not an examiner") |
| Checking every card: limits, answers, slider ranges, reachable missions | `check_round` in `generate_briefing.py` |
| Repairing cards that fail the checks | a **coding model** (Flint 1.1, GLM 5.3, Gemma 4 31B: free), given the format's schema and the exact error |
| Checking the facts | the strongest model available (Gemini 4 Hydrogen; GLM 5.3 once Gemini's share of the day is used), never the model that wrote the cards |

No model writes HTML or JavaScript, so a bad reply can lose a card but cannot break the page. When no decision
model answers, the formats rotate by day.

### The health bar

At the top of the play page, one line says whether the show's machinery is working:

- 🟢 **All working**: every model asked did its job.
- 🟡 **Working, on backups**: a model failed (overloaded, empty answer, gone from the free list) and another
  did the job. Nothing to do.
- 🔴 **Needs you**: nothing did a job, a key was refused, or no episode run
  has finished for 18 hours. The row says what to do.

Tap it for one row per job (writing, fact check, card repair, thread scoring, voices, sources, free limits) with
each model it tried, whether a model had to check its own writing, and a link to the run's log. The **Writing**
row turns yellow when something had to be repaired in the script: a model's working notes cut out, a script
written twice, or a rewrite that came back far too long and was not used. The **Sources** row gives the threads
from Hacker News, Slashdot, Lemmy and Lobsters, and how many stories were about science; it turns yellow when Hacker
News, Slashdot or Lemmy gave nothing, or there was no science, so the episode is AI only. Each episode run writes it into
`quiz.json`.

### One-tap feedback

Without setup, **Send** opens GitHub with the feedback filled in and you press "Create". To send from the page
itself (and automatically when you close a game): open **Settings** at the bottom of the page and paste a
fine-grained GitHub token for this repository only, with the permission **Issues: Read and write**. It is
stored only in that browser.

### The hands-on pictures

Each `lab` card is built around one **template**: a picture with sliders whose maths is written and tested
once, in `generate_briefing.py` (`TEMPLATES`, 17 so far) and drawn by `quiz.html`:

| Template | The picture | Fits stories about |
|---|---|---|
| `saturation` | a tank filling towards a level | gases loading into tissue, drugs building up, charging, cooling |
| `doubling` | a grid of blocks doubling or halving | compute growth, bacteria, radioactive decay, drug clearance |
| `chain` | 12 runs, each breaking at its first failed step | AI agents' multi-step tasks, rolled throughput yield |
| `base_rate` | 1000 dots: real cases, misses and false alarms | screening tests, AI-text detectors, inspection |
| `threshold` | two overlapping bell curves and a cut-off | good vs bad parts, healthy vs sick, spam filters |
| `sampling` | 20 repeat experiments closing in on the truth | benchmarks, clinical trials, polls, sampling plans |
| `gradient_descent` | a ball stepping down an error bowl | training a model, learning rate, over-correcting loops |
| `softmax` | next-word bars and a "Generate" button | how a language model picks words, temperature |
| `flow` | particles crossing a membrane from high to low | partial pressure in the lungs, heat, batteries |
| `inverse_square` | light spreading over a growing area | sunlight, radiation dose, signal strength, gravity |
| `bottleneck` | pipes with the narrowest stage marked | AI inference, production lines, hospitals |
| `model_memory` | a memory bar that overflows when the model doesn't fit | running models locally or on phones, quantization |
| `tries` | 12 runs retrying until the first success | agents retrying (and the bill), random tests finding rare bugs |
| `risk` | two crowds, without and with treatment, the spared marked | "cuts the risk by X%", absolute risk, number needed to treat |
| `buoyancy` | a block floating with most of it below the waterline | icebergs, ships, mountains floating on the mantle |
| `compression` | a balloon shrinking next to a water drop that barely does | deep-sea animals, divers' and whales' lungs, hulls |
| `vectors` | two arrows, the projection and what is left | embeddings, search by meaning, editing model weights |

The last six were added after reviewing the episodes of 27 October to 3 November 2026: of that week's 33
segments, about 10 fitted the first eleven templates and about 21 fit the seventeen. Most of the rest have no
quantity to play with (policy, lawsuits, a firmware hack) and get the other card formats instead.

For a `lab`, the model fills in only the story: realistic values, plain labels and a mission ("Find the
learning rate that settles in 8 steps"). It never writes code or formulas for a template. Every value is held to
the template's limits. A mission the sliders cannot reach, or one already solved at the start, is replaced by a
built-in one ("Move the sliders until ... reads about ..."), so the card is kept.

Every story also gets one **spare card** in a further format. It is written and checked with the others and
shown only when a card was dropped, so a story does not end up with a single card.

## Files you edit

- `due.py`: when each edition starts and should be ready (or set `MORNING_START` / `EVENING_START` below).
- Discussion titles are sorted into AI or science by their words (a new climate model is science, not AI).
  The Lemmy communities are a setting (`LEMMY_COMMUNITIES`, below).
- `interests.txt`: what you personally want more of. Matching threads rank higher.
- `feeds.txt`: trusted outlets used to confirm stories (Hugging Face Daily Papers and Hacker News are built in).

## Cost: free by default

| Job | Used, in order |
|---|---|
| Writing | **Gemini 4 Hydrogen** (free key), then OpenRouter free models (Nemotron 3 Ultra, GLM 5.3, Nemotron 3.5 Super VL, Gemma 4 31B). Once a model works, it keeps writing the rest of the episode. |
| Scoring threads, choosing game templates | Perplexity Decider Flash V1.3, Decider V1.3 and LingDT Decision Fast (free, through OpenRouter's Decisions API), then Nemotron 3.5 Super VL answering the same questions as JSON. Eight at a time for up to 4 minutes (`SCORING_BUDGET_S`); threads not scored by then are scored in one batched call. |
| Checking a claim found only in a discussion | Gemini 4 Hydrogen with Google Search, at most twice a run. The pages it cites are fetched and read; only a page that could be read counts as a source. |
| Game cards | Written by the writing chain, repaired by free coding models (Flint 1.1, GLM 5.3, Gemma 4 31B), fact-checked by `CHECK_MODELS` (Gemini 4 Hydrogen, then GLM 5.3, Super VL, Gemma 4). |
| Fact check and re-check of each script, topics, quiz, dossier notes | OpenRouter free models (Nemotron 3.5 Super VL, GLM 5.3, Gemma 4). The model that wrote a script checks it only when no other model answers, and the health bar says so. Gemini only as a last resort. |
| Voices | Fish Audio S3 Pro (OpenRouter, free, three requests in flight); if S3 refuses, the whole episode is voiced again with S2.1 Pro Free, so the hosts never change voice halfway. Then Gemini TTS (free key), then Edge. |

**Gemini 4 Hydrogen's free allowance is 5 requests a minute and 20 a day** (AI Studio → Rate Limit, November
2026). The day resets at midnight Pacific time, so one day covers an evening edition and the next morning's.
The script counts its requests, spaces them 12.5 seconds apart and gives each run half the day (10). An episode
uses about nine: choosing the stories, two scripts, two rewrites, two sets of cards, the card check and the
greeting, plus up to two web searches. When a run's share is used, OpenRouter's free models take over; the last
line of the log shows the count. A paid Gemini tier only needs `GEMINI_DAILY` raised. The older Gemini text
models are no longer used: 3.8 Flash and 3.7 Flash timed out on every script from 6 to 14 November, and 3.5
Flash-Lite returned broken JSON. (Gemini TTS is still the second choice for the voices.)

An empty answer counts as a failure (until 16 Dec 2026 it counted as a success, so Nemotron 3.5 Super VL and
Lightning answered every script check of 15 Dec with nothing and were never rested: 12-16 minutes an episode).
Free models that reason by default get a reasoning budget, so they cannot spend the whole answer thinking.
A model that times out is skipped for the rest of the run, and a model whose last call of a run failed then
**rests for 16 hours** (doubling each time, at most 48): it goes to the back of every chain until then - unless
it answered more often than it failed in that run. (On 17 Dec 2026 Gemini wrote five requests of the morning
episode, answered the sixth with nothing and was rested, so the evening would have gone to a weaker model.) A
limit that was reached (HTTP 429) is not a failure and causes no rest. When Gemini answers with nothing, the log
now says why (an error inside the reply, a blocked request, or the thinking and answer token counts), and a reply
that just stops is tried once more. The first version of this rule rested a model
for 6 hours, less than the gap between editions, and only if it had never answered - so it did not catch a
model that answers short requests and times out on long ones.

The free model list was read from OpenRouter on 15 December 2026. Gone by then and removed: ERNIE 5.5 Flash
Preview, Particle-1, North Mini Code and Flint 1.0 (the last three were all the free card-repair models). Added:
GLM 5.3, Flint 1.1, LingDT Decision Fast and Fish Audio S3 Pro. Not used, on purpose: Muse Ember 1.1 (listed as
free, but its free endpoint answered "unavailable for free" on 16 Dec), LiquidAI
LFM (may train on prompts), ScaleDown Toolcall (never writes text), Nemotron Nano Omni (built for image, audio and
video input), HeyGen Voice Turbo (other voices than Sarah and Laura, 5,000 characters a request). The Decisions
API moved from `/api/alpha/decisions` to `/api/v1/decisions`; the old address is tried when the new one is missing.
If its replies change shape, the answers are ignored and Super VL takes over.

GitHub Models is no longer a fallback. GitHub retired the service on 30 July 2026 (playground, catalogue and
inference API, for every customer), and its addresses now answer `OK` as plain text instead of a model list. The
`github:auto` entry, the `GITHUB_MODELS` variable and the workflow's `models: read` permission are removed. A
`github:` entry still present in `WRITER_MODELS`, `HELPER_MODELS` or `CHECK_MODELS` is ignored with one line in
the log; delete it from the variable, and delete the `GITHUB_MODELS` variable if you set one.

NVIDIA's free endpoints log prompts. Public forum threads are fine, but never send company or confidential
documents to a free model.

OpenRouter's free models (text and Fish) share one daily request limit that resets at 00:00 UTC.
The script counts its own requests and keeps a reserve for writing.

## Settings (Settings → Secrets and variables → Actions)

Secrets: `GEMINI_API_KEY`, `OPENROUTER_API_KEY`.

Optional variables:

| Variable | Default | Meaning |
|---|---|---|
| `MORNING_START`, `EVENING_START` | `06:00`, `15:00` | When each edition may start (India time). Ready about 40 minutes later |
| `WAIT_AHEAD_MIN` | `150` | A check that arrives this many minutes before a start time waits for it. `0` = never wait |
| `EPISODE_MINUTES` | `20` | Weekday episode length (15 = 1 topic, 20 = 2, 30 = 3). The Run workflow button also has a minutes box |
| `SUNDAY_MINUTES` | `45` | Longest Sunday deep dive. Shorter if the free budget is low |
| `FACT_CHECK` | `true` | Draft, fact-check, rewrite and re-check for each topic |
| `TERM_CAP` | `6` | Specialist terms allowed in one story. Depth votes move it (4 after "too technical", 9 after "too basic") |
| `GEMINI_MODEL` | `gemini-4-hydrogen` | The one Gemini text model used |
| `GEMINI_DAILY` | `20` | Its free requests a day (each run uses at most half). Raise it on a paid tier |
| `GEMINI_THINKING` | `medium` | How long it reasons before writing: `low`, `medium`, `high` or `xhigh`. Higher is slower |
| `FISH_TEMPO_A`, `FISH_TEMPO_B` | `1.08`, `1.0` | Speaking speed for Sarah and Laura. Each "too fast" / "too slow" vote on the quiz page moves both 4% (at most 12%) |
| `FISH_WORKERS` | `3` | Fish requests in flight at once (starts stay 3.2 s apart). `1` = one at a time |
| `TARGET_LUFS` | `-16` | Loudness of the finished episode (the podcast standard). `off` keeps the raw voices, which were about 10 dB quieter |
| `SEGMENT_CHIME` | `true` | A soft chime between segments. `false` leaves a short pause instead |
| `OPENROUTER_FREE_DAILY` | `1000` | Your OpenRouter free-model daily limit (1000 after buying $10 of credits; 50 otherwise) |
| `OPENROUTER_DAILY_USD` | `0` | Spend cap for paid models. Leave at 0 to stay free |
| `WRITER_MODELS`, `HELPER_MODELS`, `CHECK_MODELS` | free chains | e.g. `gemini:gemini-4-hydrogen,openrouter:free` |
| `OPENROUTER_FREE_MODELS` | Nemotron / Gemma | Replace the free model lists, comma-separated |
| `DECISION_MODELS` | Perplexity Decider Flash V1.3, Decider V1.3, LingDT Decision Fast, Nemotron 3.5 Super VL (all free) | Models that score each thread and choose the game's templates. A paid one that charges money is dropped while the cap is 0 |
| `FISH_MODEL` | `fish-audio/s3-pro:free,fish-audio/s2.1-pro-free:free` | Fish models for the voices, in order. `fish-audio/s2.1-pro-free:free` alone goes back to the old voice without a code change |
| `CODER_MODELS` | `openrouter:free,…` | Models that repair game cards (the free coding models first) |
| `WEB_CHECK_MODEL` | `gemini:gemini-4-hydrogen` | Web check for claims found only in a discussion (Gemini with Google Search). An OpenRouter decision model can be named instead. `off` disables it |
| `SCORING` | `auto` | `batch` or `decisions` |
| `LEMMY_COMMUNITIES` | `lemmy.world/science\|2\|science,lemmy.ml/science\|2\|science,lemmy.world/health\|2\|science,lemmy.ml/space\|1\|science,lemmy.world/technology\|1\|auto,futurology.today/futurology\|1\|auto,sh.itjust.works/localllama\|2\|ai,lemmy.ml/artificial_intel\|1\|ai` | Lemmy communities read each episode: `server/community\|weight\|subject`, comma-separated. `auto` sorts each title into AI or science. Empty value = the default |
| `FISH_VOICE_A`, `FISH_VOICE_B` | set | Fish Audio voice ids for Sarah and Laura |
