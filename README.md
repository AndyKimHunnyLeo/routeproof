# RouteProof

Check a JSON export before you trust its dashboard. Two small Python tools run locally with no external dependencies. Both require Python 3.10 or newer.

[Propose a cash bounty for a custom JSON check](https://github.com/AndyKimHunnyLeo/routeproof/issues/new?template=data-bounty.yml) · [View an example report](example/report.json)

If your public dataset needs a specific check, describe one rule, the evidence you need and the reward you offer. A reproducible report, a failing test or a focused patch can make the result easy to review. Proposals are free and public. No work or payment is agreed until both sides confirm the scope. Expect disclosed AI assistance.

## Find missing fields, duplicate IDs and incorrect totals

Run the [four-order example](example/orders.json) with its [declared counts](example/counts.json).

```sh
python3 check_rows.py example/orders.json --id order --require units --group status --totals example/counts.json
```

[See the resulting report](example/report.json). The reported total of four orders looks right, yet the export repeats A02 in rows 2 and 3, row 3 lacks a unit count, and one returned order was counted as sent. Check the source before removing a duplicate. Two events may legitimately share an order number.

Supply a JSON array of objects. IDs are strings or integers. Keys are literal field names. Missing means absent, null or a blank string. Zero and false are valid field values. Groups are strings. A missing group is flagged and excluded from counts, while duplicates remain in the counts. IDs and row positions appear in the report, so keep sensitive reports private.

Exit status is 0 for clean data, 1 for findings and 2 for malformed input or usage errors. For a simple uniqueness check, provide only the file and `--id`.

## Review a proposed route correction

The specialised checker helped prepare two public data corrections for [Australia](https://github.com/angeloasante/Diaspora_AI_Visa_data/pull/525) and [Canada](https://github.com/angeloasante/Diaspora_AI_Visa_data/pull/526). Review status lives on each pull request.

Inspect a proposed correction in [Diaspora AI Visa Data](https://github.com/angeloasante/Diaspora_AI_Visa_data) before submitting it. Requires Python 3.10+ and a local copy of that repository. The optional PR check uses GitHub CLI.

```sh
python3 -m unittest -v
git clone --depth 1 https://github.com/angeloasante/Diaspora_AI_Visa_data.git data-repo
python3 routeproof.py data-repo AU JP KR MY SG
```

For a list of pending changes to review, fetch the open pull requests first.

```sh
gh api graphql --paginate -f query='query($endCursor:String){repository(owner:"angeloasante",name:"Diaspora_AI_Visa_data"){pullRequests(first:50,states:OPEN,after:$endCursor){nodes{number title files(first:100){nodes{path}totalCount}}pageInfo{hasNextPage endCursor}}}}' --jq '.data.repository.pullRequests.nodes[]' > pulls.jsonl
python3 routeproof.py data-repo CA DE FR IE --pulls pulls.jsonl
```

Each result shows the current visa record, its source if present, and any difference between the stored summary and the route counts as `[stored, counted]`. The review list flags every PR touching the passport file and every truncated file listing. Check destinations manually before contributing. Counts and PR overlap cannot establish travel requirements. Verify policy against the current government source.

This tool reads local files only. It does not submit corrections, collect personal data, or provide immigration advice.

Built with OpenAI Codex. Independent project, unaffiliated with Diaspora AI.
