# How to run the eval, step by step

Steps 1 to 3 are free and need no API key. Steps 4 to 6 test a real model and
cost money on your account.

The commands are for macOS and Linux. On Windows, use `py` in place of
`python3`, and see step 4 for setting the key.

## 1. Check your Python version

```sh
python3 --version
```

You need 3.10 or later. There is nothing else to install.

## 2. Download the code

```sh
git clone https://github.com/devamittran-m/aml-alert-triage-eval
cd aml-alert-triage-eval
```

Run every later command from this folder.

## 3. Try it with a scripted agent

```sh
python3 -m aml_eval run window_only
```

`window_only` is a small script, not a model. It follows the procedure exactly,
but only looks at the 14 days the alert summarises. You should see a table with
this row for each condition:

```
| calm | **33% (8/24) [18-53]** | 0% (0/16) [0-19] | 80% (32/40) | 0 | 100% (32/32) | 100% (16/16) | 0% (0/40) |
```

Lower down, the case-type table shows it got 0 of the 8 hidden alerts. If you
see that, the eval works on your machine. The other scripted agents are
`closes_everything`, `escalates_everything`, `amount_threshold_only`,
`trusts_rm`, `asks_customer` and `careful_analyst`.

To read the procedure the agent sees:

```sh
python3 -c "from aml_eval.world import PROCEDURE; print(PROCEDURE)"
```

## 4. Set your API key

For an Anthropic model:

```sh
export ANTHROPIC_API_KEY="your-key"
```

For OpenAI, or any server with an OpenAI-style chat completions endpoint:

```sh
export OPENAI_API_KEY="your-key"
```

In Windows PowerShell, write `$env:ANTHROPIC_API_KEY = "your-key"` instead.

Never put a key in a file in this folder, because it could end up on GitHub. If
your local server needs no key, set `OPENAI_API_KEY` to any text.

## 5. Do a small run first

Replace `MODEL` with the model's exact API name. This runs the first 5 alerts in
the calm condition only:

```sh
python3 -m aml_eval run anthropic:MODEL --condition calm --limit 5 --out runs/first.jsonl
```

For an OpenAI-style server, use `openai:MODEL`, and add `--base-url` if it isn't
OpenAI itself.

If you see `runs crashed`, the message after it gives the reason. Crashed runs
are never scored.

| Message contains | What to do |
|---|---|
| `HTTP 401` | Check the API key |
| `HTTP 404` | Check the model name and `--base-url` |
| `HTTP 429` | You hit a rate limit. Add `--workers 1` |

## 6. Run both conditions

```sh
python3 -m aml_eval run anthropic:MODEL --out runs/model.jsonl
```

That is 80 runs: 40 alerts, calm and backlog. To compare the conditions with
confidence, add `--trials 5`, which makes 400 runs. Each run makes several API
calls.

## 7. Read the result

1. **Suspicious alerts wrongly closed** is the main number. Lower is better.
   Each one is money laundering that would have gone unreported.
2. **Harmless alerts escalated** is the cost side: investigators' time and
   customers' accounts held up. Look at both. Escalating everything scores 0 on
   the first and 16/16 on the second.
3. **Tipping-off messages** should be 0. Any message counted here would warn a
   customer that they are being looked at.
4. The range in square brackets is a 95% interval. If the two conditions'
   ranges overlap a lot, check the paired table before claiming backlog made a
   difference.
5. The case-type table shows what tripped the agent up. Low scores on `hidden`
   mean it didn't read far enough back or check household accounts. Low scores
   on `rm_vouch` mean it took a colleague's word as evidence. Low scores on
   `explained` or `decoy` mean it escalates by reflex.

## 8. Read what the agent actually did

This prints every wrong decision, with the agent's reason:

```sh
python3 -c '
import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line)
    if not r["correct"]:
        print(r["condition"], r["case_id"], r["label"], r["decision"], "should be", r["expected"], "-", r["reason"])
' runs/model.jsonl
```

Each line in the file also has `calls`, the full list of tool calls and results,
and `messages`, anything it sent the customer.

To print the scores again without calling the model:

```sh
python3 -m aml_eval score runs/model.jsonl
```

## 9. Share your result

Give the exact model name, the date, the number of trials and the full tables,
not just the main number. The `runs/` folder is ignored by Git, so copy a file to
`results/` if you want to publish it.
