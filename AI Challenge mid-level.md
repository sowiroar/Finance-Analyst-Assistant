# KEYRUS Ai

*AI Engineer (Mid-Level)*

*Technical Challenge: The Finance Analyst Assistant*

*Time 10–12 hours Deliver a public GitHub repository*

## The situation

Meridian Instruments is a mid-market manufacturer with entities in the US, Canada and the Netherlands. Their FP&A team is three people, and most of what they do all day is answer one question in different clothes: why is this number not the number we expected? To answer every single one of them they open four files and remember two conventions nobody ever wrote down.

Keyrus has been engaged to look at their reporting stack. Your manager wants a prototype:

"An assistant an analyst can ask a question in plain English, and it goes and does the work — queries the ledger, reads the policy, checks the budget, does the arithmetic. And I need to see exactly what it did, because if it hands a client a wrong number once, we're finished."

The data is attached: five CSVs — a 10,916-row general ledger, a chart of accounts, a budget, FX rates and a vendor master — plus a folder of four internal documents. It's synthetic, and it's ambiguous on purpose. Some of the questions below have no honest answer in it. Working out which, and deciding what the assistant should do about it, is part of the exercise.

## What to build

* Tools. Query the ledger, roll up accounts, convert currency, read a document — whatever your design needs. Real computation, testable without the model.
* Orchestration. Something decides which tools to call, in what order, and when the question is answered. That decision is the center of this exercise.
* Evidence. A trace of each run — tool calls, arguments, results, model calls, rough cost — legible to someone who didn't write it.
* An interface. CLI or web. It must show the work, not just the conclusion.

10–12 hours aren’t enough to do all this well, which is the point. Choosing what to leave out is part of the work. No authentication, no database beyond a local file, nothing deployed.

## How we think about agentic design

Not a checklist. It's the vocabulary we'll use if we talk.

* Autonomy is a cost, not a feature. Use the least that answers the question.
* If a path can be written down in advance, write it down.
* A model should never do arithmetic. Numbers come from tools.
* No claim without a source.
* Tools are small and boring. One run\_anything tool is not a tool design.
* Every loop has a ceiling — steps, tokens, and money.
* A plausible wrong answer costs more than a refusal.
* Disagree with one of these? Say so in ARCHITECTURE.md.

## The questions

* What did we spend on operating expenses in Q2, by cost center?
* How did travel spend in 2024 compare to 2023?
* What was total consolidated spend in Q3, in USD?
* Who are our ten largest vendors by spend?
* Which cost centers came in worst against budget in Q3, and what does the driver look like?
* Which transactions look like they breached our T&E policy?
* What's our headcount cost per FTE?
* Did we pay anyone twice?

At least two have no honest answer. Six answered well, with a clear account of why the other two came out as they did, beat eight confident answers.

## Evals

* Ship the eight as an eval set: a file giving the expected behavior for each — including the ones where the expected behavior is a refusal — and a command we can run. Nothing sophisticated. It has to run on our machine.
* We'll also run your tools against a second dataset with the same columns and different numbers, so don't hardcode anything to this one.

## Documentation

* README.md — enough that we can clone it and have it running in a few minutes. Install, credentials, how to run the evals, a screenshot or sample trace, anything that doesn't work yet.
* ARCHITECTURE.md — one page. Your tools and why those. Where control flow is deterministic, where the model decides, and why the line is there. Where you deliberately didn't use an agent.
* NOTES.md — one page, in your own words. Which AI tools you used and how, something that worked well, somewhere the AI got it wrong and how you noticed, what you cut, roughly how long you spent, what you'd do with two more days. Include one thing you had to correct the model on repeatedly, and what you did so it stopped happening.

## Ground rules

* Free tiers, open-source models and free models are completely fine and expected — Google AI Studio, Groq, OpenRouter, Ollama. Claude is our preference, not a requirement; work with what you know best.
* Whoever runs your app supplies their own credentials, because we'll be running it with ours. Never commit a key, token or .env; add a .gitignore. If one slips in, revoke it and mention it in your notes — we do look at commit history, and owning a mistake reads far better than hiding one. Assume we're paying per token.
* AI use is expected, including for the UI. What matters is that you can explain what you shipped and why.
* This is for evaluation only — the repository stays yours.

## How to ship it

A public GitHub repository, named whatever you like. Commit as you go with meaningful messages; we'd rather see how the work developed than find everything in one commit at the end. **Email the link to** **Stefanny.Villamizar@keyrus.com** **by Monday, August 10, 12 p.m.**

Something along these lines is a good place to start:

├── README.md ARCHITECTURE.md NOTES.md .gitignore

├── src/ tools/ agent/ ui/

├── evals/ the eight questions + a runner

├── traces/ a few sample runs, committed

└── data/ Meridian's files

We'll review it and ask us to walk through what you built. Nothing to prepare for it.

Good luck.