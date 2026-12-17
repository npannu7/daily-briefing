#!/usr/bin/env python3
"""
Check models: one small test of every model the podcast uses, without making an episode.

  - each free text model: a one-line JSON request, then (for the checking models) a real-size fact check of the
    latest transcript - the request that came back empty from two models on every script of 15 Dec 2026;
  - each decision model: one typed question;
  - each Fish Audio model: one sentence per host, saved to check/ so the two can be compared by ear.

Run by the "Check models" workflow (a button on the Actions tab, and on every push of model code to a claude/
branch, before it reaches main). Uses about 25 of the day's free OpenRouter requests and no Gemini requests.
Writes a table to the run's summary page. Exit code 1 when a whole job has no working model.
"""
import json
import os
import sys
import time
from pathlib import Path

import generate_briefing as g

OUT = Path("check")
TINY = 'Reply with this JSON and nothing else: {"ok": true}'


def run_text(model, prompt, json_mode=True):
    t0 = time.time()
    try:
        status, text, err = g._openrouter(model, prompt, json_mode, "writer")
    except Exception as e:   # noqa: BLE001 - a test reports every failure
        status, text, err = 0, "", str(e)
    secs = time.time() - t0
    if status == 200 and text:
        try:
            g.parse_json(text)
            return "ok", f"{g.words(text)} words, {secs:.0f} s"
        except (ValueError, TypeError):
            return "bad", f"not JSON ({g.words(text)} words, {secs:.0f} s)"
    return ("limit" if status == 429 else "bad"), f"{err or 'HTTP ' + str(status)} ({secs:.0f} s)"[:160]


def check_prompt():
    """The fact check as the episode sends it, on the newest transcript (about 1500 words)."""
    latest = sorted(Path("transcripts").glob("*.txt"))[-1]
    script = " ".join(latest.read_text(encoding="utf-8").split()[:1500])
    return (f"You are the fact-checker of a podcast. Check this script for claims, numbers and specialist terms "
            f"that a listener would need explained.\n\nSCRIPT:\n{script}\n\nReturn JSON only: "
            '{"problems": [{"quote": "...", "issue": "...", "fix": "..."}], "terms": ["..."]}')


def run_rewrite(model):
    """A real-size rewrite as the episode asks for it: does the model answer within its thinking budget, and does
    the dialogue come back without notes or a second copy? (17 Dec 2026: Nemotron 3 Ultra thought for 283 s and
    answered nothing; Gemini answered with the script twice and its checking in between.)"""
    latest = sorted(Path("transcripts").glob("*.txt"))[-1]
    turns = [l for l in latest.read_text(encoding="utf-8").splitlines() if l[:6] in (f"{g.A}:", f"{g.B}:")][:40]
    prompt = (f"Revise this podcast segment. Keep the format (every line \"{g.A}: ...\" or \"{g.B}: ...\"). At most "
              f"one number per turn; shorten it to about 500 words.\n\nSCRIPT:\n" + "\n".join(turns)
              + "\n\nReturn only the revised dialogue.")
    t0 = time.time()
    try:
        status, text, err = g._openrouter(model, prompt, False, "writer")
    except Exception as e:   # noqa: BLE001 - a test reports every failure
        status, text, err = 0, "", str(e)
    secs = time.time() - t0
    if status != 200 or not text:
        return ("limit" if status == 429 else "bad"), f"{err or 'HTTP ' + str(status)} ({secs:.0f} s)"[:160]
    before = g.CUT_TURNS[0]
    out = g.parse_dialogue(text)
    n = g.turns_words(out)
    cut = g.CUT_TURNS[0] - before
    return ("ok" if n >= 250 and not cut else "bad"), (f"{len(out)} turns, {n} words, {secs:.0f} s"
                                                       + (f", notes cut from {cut} turn(s)" if cut else ""))


def run_fish(model):
    import requests
    OUT.mkdir(exist_ok=True)
    notes = []
    for spk, voice, line in ((g.A, g.FISH_VOICES[0], "Good morning. Here is what people are saying, and what the "
                                                     "evidence shows."),
                             (g.B, g.FISH_VOICES[1], "And before we get carried away, let's look at what was "
                                                     "actually measured.")):
        g.free_pace()
        t0 = time.time()
        r = requests.post("https://openrouter.ai/api/v1/audio/speech", timeout=(20, 180),
                          json={"model": model, "input": line, "voice": voice, "response_format": "mp3"},
                          headers={"Authorization": f"Bearer {g.OPENROUTER_API_KEY}",
                                   "HTTP-Referer": g.PAGES_URL, "X-Title": g.SHOW_TITLE})
        g.note_free()
        if r.status_code != 200 or not r.content or r.headers.get("content-type", "").startswith("application/json"):
            gen = r.headers.get("X-Generation-Id", "")
            return "bad", f"{spk}: HTTP {r.status_code} {r.text[:120]}" + (f" (generation {gen})" if gen else "")
        name = OUT / f"{model.split('/')[-1].replace(':', '_')}_{spk.lower()}.mp3"
        name.write_bytes(r.content)
        notes.append(f"{spk} {len(r.content) // 1024} KB in {time.time() - t0:.0f} s")
    return "ok", "; ".join(notes) + " - listen in the run's artifacts"


def main():
    if not g.OPENROUTER_API_KEY:
        sys.exit("OPENROUTER_API_KEY is not set.")
    rows, jobs = [], {}
    text_models = list(dict.fromkeys(g.FREE_WRITERS + g.FREE_HELPERS + g.FREE_CHECKERS + g.FREE_CODERS))
    checkers = set(g.FREE_HELPERS + g.FREE_CHECKERS)
    long_prompt = check_prompt()
    for m in text_models:
        state, note = run_text(m, TINY)
        rows.append(("Short reply", m, state, note))
        if m in checkers:
            state, note = run_text(m, long_prompt)
            rows.append(("Script check", m, state, note))
        if m == g.FREE_WRITERS[0]:   # the free writer that takes over when Gemini cannot write
            rows.append(("Script rewrite", m, *run_rewrite(m)))
        for job, group in (("Writing", g.FREE_WRITERS), ("Fact check", g.FREE_CHECKERS + g.FREE_HELPERS),
                           ("Card repair", g.FREE_CODERS)):
            if m in group:
                jobs.setdefault(job, []).append(state == "ok")
    q = {"relevant": {"type": "noul", "instructions": "Is this about artificial intelligence?",
                      "criteria": {"true": "Yes", "false": "No"}}}
    for m in g.DECISION_MODELS:
        t0 = time.time()
        free = m.endswith(":free")
        ans = (g.decide_chat(m, "A new open model beats GPT on coding tests", q) if free and not m.startswith(g.DECISIONS_ONLY)
               else g.decide_api(m, "A new open model beats GPT on coding tests", q))
        ok = bool(ans and "relevant" in ans)
        rows.append(("Decision", m, "ok" if ok else "bad",
                     (f"P(yes) = {ans['relevant'].get('noul', '?'):.2f}" if ok and "noul" in ans["relevant"] else
                      g.LAST_WHY.get(m, "no answer")) + f" ({time.time() - t0:.0f} s)"))
        jobs.setdefault("Thread scoring", []).append(ok)
    for m in g.FISH_MODELS:
        state, note = run_fish(m)
        rows.append(("Voices", m, state, note))
        jobs.setdefault("Voices", []).append(state == "ok")

    icon = {"ok": "✓", "bad": "✗", "limit": "⏸"}
    lines = ["## Check models", "", f"Decisions address in use: `{g.DECISIONS_URLS[0]}`", "",
             "| Test | Model | | Result |", "|---|---|---|---|"]
    lines += [f"| {t} | `{m}` | {icon[s]} | {n.replace('|', '/')} |" for t, m, s, n in rows]
    dead = [j for j, oks in jobs.items() if not any(oks)]
    lines += ["", "**Every job has a working model.**" if not dead else f"**No working model for: {', '.join(dead)}**"]
    report = "\n".join(lines)
    print(report)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report + "\n")
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    sys.exit(1 if dead else 0)


if __name__ == "__main__":
    main()
