# VIX 10 · A buyer-question test for AI shopping answers

A shopper asks for a carry-on bag that fits under a seat. An assistant links to your size guide but recommends a rival bag. Did you win?

Record **one citation and zero recommendations**. A link tells you where the answer got its facts. A recommendation tells you what it suggests buying.

I’m Andrii Anuchyn. I built this worksheet for marketplace sellers who want to see which product claims survive the trip from a listing to a shopping answer.

[Use the worksheet](https://anuchyn.com/vix-10/) · [Connect an assistant](https://anuchyn.com/agents/) · [Give feedback](https://anuchyn.com/reviews/)

## Run a test

1. Pick one product category, use case and market. Keep the target brand out of the questions.
2. Generate ten questions once. Save their exact wording and the date, model, language and web settings.
3. Ask each question in a fresh chat. Record the strongest outcome for your brand and whether your own page was linked. Keep the actual answer for review.
4. Check the sources. For the carry-on, distinguish external measurements including wheels from interior packing space. Match the model and airline before correcting a listing.
5. Repeat under the same conditions. Report counts with the number tested. Ten prompts are a diagnostic sample, not a market share estimate.

## Use the local MCP server

Python 3.8 or newer, standard library only. Download vix10.py, review it and use its absolute path. The server reads JSON lines on stdin and writes responses on stdout. It makes no network requests and saves no prompts.

    codex mcp add anuchyn-vix -- python3 /absolute/path/vix10.py

For Claude Desktop, merge an entry into the existing mcpServers object with command set to the absolute Python 3 path and args set to an array containing the absolute script path. Restart the client after saving.

Ask the assistant to run vix_questions with item “carry-on bag”, use “overnight work trips” and market “UK”. Then use vix_score with observed results, for example

    {"results":[{"outcome":"absent","cited":true},{"outcome":"first","cited":false}]}

Expected counts are 2 tested, 1 mentioned, 1 recommended, 1 first and 1 cited. The four outcomes are absent, mentioned, recommended and first. First choices count as recommendations and all recommendations count as mentions. Citations are independent. Omit unanswered tests.

The tools generate prompts and count supplied observations. They do not query other assistants, access seller accounts or modify rankings.

## Feedback

Use Issues for reproducible problems with anonymized examples. Keep client data, credentials and private conversations out of public reports.
