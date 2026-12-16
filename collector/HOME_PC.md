# Reddit from a home PC

Reddit refuses requests from GitHub's servers (every hourly run since late November 2026), so the episodes have
been built from Hacker News alone. A normal home connection still works. This sets a home computer to collect
Reddit every two hours and upload it to the repository, where the next episode picks it up. About ten minutes,
once. Use a personal computer, not a work one.

The health bar on the play page shows whether it is working ("Reddit: home PC, 1 h old").

## Windows

1. Install Python 3 from python.org (tick **Add python.exe to PATH**).
2. Make a folder `C:\WeightsAndMeasures` and save
   [reddit_collector.py](https://raw.githubusercontent.com/npannu7/daily-briefing/main/collector/reddit_collector.py)
   into it (right-click the link, *Save link as*).
3. On GitHub: Settings → Developer settings → Fine-grained tokens → **Generate new token**. Repository access:
   *Only select repositories* → `daily-briefing`. Permission: **Contents: Read and write**. Nothing else.
4. In the same folder, create `collector_config.json` (Notepad is fine) with:

   ```json
   {"repo": "npannu7/daily-briefing", "github_token": "PASTE-THE-TOKEN-HERE"}
   ```

   The token stays on this computer only. Never put it in the repository.
5. Test it. Open Command Prompt and run:

   ```bat
   py C:\WeightsAndMeasures\reddit_collector.py --test
   ```

   It should list a few Reddit posts and say *Test finished - nothing uploaded*. If it says *Reddit refused this
   connection*, this connection is blocked too and the rest will not help.
6. Run it every two hours:

   ```bat
   schtasks /Create /SC HOURLY /MO 2 /TN "Weights and Measures Reddit" /TR "py C:\WeightsAndMeasures\reddit_collector.py"
   ```

The computer has to be on at some point in the few hours before 06:00 and 15:00 IST. A snapshot older than
30 hours is ignored, and the episode falls back to Hacker News as now.

## Mac or Linux

Steps 2–5 the same (use `python3` and any folder), then add to `crontab -e`:

```
0 */2 * * * python3 ~/WeightsAndMeasures/reddit_collector.py
```

## Stopping it

`schtasks /Delete /TN "Weights and Measures Reddit"` (or remove the cron line), and delete the token on GitHub.
