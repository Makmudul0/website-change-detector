# website-change-detector

Small tool I use to watch public web pages for text changes. It saves the visible text of a page on the first run and compares it on later runs. Script and style content is ignored so the snapshot stays clean.

## How it works

1. Give it one or more page urls.
2. First run saves a snapshot in `state.json`.
3. Later runs fetch the page again and compare the text.
4. If something changed it prints the page url and can show the changed lines with `--show-diff`.

The exit code is 1 when a change is found and 0 when nothing changed. That makes it easy to use in cron or in a small shell script that sends an alert.

## Usage

```
python3 check_changes.py --url https://example.com
python3 check_changes.py --url https://example.com --url https://www.python.org --show-diff
python3 check_changes.py --url https://example.com --state my_state.json
```

No extra packages needed. It only uses the Python standard library and needs Python 3.8 or newer.

See `sample_output.txt` for real output from my test runs.
