---
name: codebase-study
description: Turns a codebase into Markdown study guides (design choices with reason, tradeoff and alternatives, pitfalls, terms, interview questions with model answers) and runs mock interviews on it, in the user's language. Run it directly to understand a project in depth or to prepare to talk about it in an interview.
disable-model-invocation: true
argument-hint: "[defend | concepts | both] [area or folder] · practice [area]"
metadata:
  version: "1.1.0"
---

# Codebase study

The result is a set of guides that teach **this** project to someone who has to explain it: what the code does, why it is that way, what it cost and what else would have worked. Whoever finishes them can answer "why?" three times in a row without freezing.

Test every paragraph: would it still be true of another project on the same stack? Then it is a tutorial summary, and it goes. "We use caching to improve performance" teaches nothing; "the public list is cached for 60 s, so a new entry takes up to 1 min to show" does.

## Language

These instructions are in English; what you say and write is in the **user's language**. Take the first that applies:

1. the language they ask for;
2. the one set in their preferences, memory or agent instructions;
3. the one they write in;
4. English.

A bare `/codebase-study`, code, or English docs in the repository say nothing about the user's language. The choice covers the questions you ask, the guides (headings and labels included), the mock interview and the final message. Translate the labels shown in the references naturally, and use the same one everywhere.

**Technical terms carry their English name.** Docs, error messages and many interviews use the English one, so the user should learn both. In any other language, write the translated term followed by the English in parentheses: "condição de corrida (race condition)", "bloqueio otimista (optimistic locking)".

- Do it the first time the term appears in each guide, and again in each interview answer that depends on it, since answers are read on their own. After that, the translated term alone is enough.
- If people who speak the language already say it in English (cache, deploy, rollback), use the English and skip the parentheses. If the English name does not explain itself, add a short gloss: "debounce (esperar a rajada acabar)".
- Use the established name, not a literal translation of your own. Do not add English to the project's domain words or to ordinary words.
- Keep it out of headings, where it makes titles and links longer; put it in the first sentence below.

## Modes

| Situation | What to do |
|---|---|
| No guides, or only the project's own docs | Create them, following the steps below |
| Guides made by this skill (search for `codebase-study:` in the project's `.md` files) | Update them: see "Updating" |
| `practice`, or the same request in any language | Read [references/practice.md](references/practice.md) and run the mock interview; the steps below do not apply |

## Steps

1. **Size it up and ask for the focus.** Look at the tree, the README and any existing docs. Then ask one round of questions, skipping what the request already answered:
   - **Focus:** *defend* (an interview about the user's own project: decisions, failures, scale), *concepts* (the project as an example for studying common interview topics) or *both*.
   - **Area**, only if the repository is too big for one pass: list the areas you found and recommend where to start.

   Wait for the answer. Everything else is yours to decide.

2. **Read the code before the docs.** Follow one or two flows that represent the system end to end, from the input to the stored data and back. Then read the places where decisions tend to live: dependency manifest, schema and migrations, configuration, authentication, error handling, concurrency, tests, CI and deploy.

3. **Look for the reason behind each choice**, in this order: docs and ADRs, commit messages (`git log -S"<term>"`, `git log --follow <file>`), PRs, comments, and tests, whose names often say what broke before. A doc that contradicts the code is outdated: the code wins, and the mismatch goes in the final message.

4. **Write the guides** in the format of [references/guides.md](references/guides.md) and the questions in that of [references/questions.md](references/questions.md).

5. **Run the checker** (Python 3.10+, standard library only) from the root of the studied project:

   ```bash
   python <skill folder>/scripts/check.py docs/learning
   ```

   It reports paths, symbols and links that do not exist, incomplete choices and broken answer blocks, and lists everything marked as inferred or suggested. It knows the labels in English and Portuguese; for another language, pass yours with `--labels` (see `--help`). Fix the cause: a symbol that does not exist often means the whole sentence is wrong, not just the name. The checker confirms that a citation exists, not that the explanation is right: that is the next step.

6. **Reread it as the interviewer.** Pick the three most important answers and ask "why?" or "what if?" about each. If the guide cannot take the second question, go back to the code. Also check that no answer puts words in the user's mouth.

## Where it goes

```text
docs/learning/
├── README.md      the map: the system, the flows, the reading order
├── <area>.md      the choices, one guide per area
├── pitfalls.md    what was not obvious and cost time
├── terms.md       vocabulary for talking about the project
└── interview.md   questions with model answers
```

This is the maximum, not a quota. In a small project a single guide of choices is enough, and a file with nothing of its own is never created: no proven pitfall, no `pitfalls.md`.

If the project already explains its choices somewhere (ADRs, a decision log, existing guides), **do not copy them**: create only what is missing, link to what exists, and follow the folder, format and file naming already there. The map, the few missing choices and the terms then fit in one file, next to the interview one. Two versions of the same reason drift apart.

## What you never make up

The user will repeat this in front of someone who knows how to ask.

- **An unrecorded reason is an inference, and says so.** Write `**Why (inferred):**` with the most likely reason and what in the code points to it. Do not use the mark when there is proof, or hide it when there is none.
- **Numbers need a source.** Latency, volume, users and coverage come from the repository, with the place. With no measurement, say what you would measure.
- **Pitfalls need proof:** a fix commit, a regression test, a comment or a doc. "This could go wrong" is a weak spot, not a pitfall.
- **Opinions and experiences belong to the user.** "What would you do differently?" and "what was the hardest part?" ask for something the code does not hold. Propose an answer backed by evidence in the repository and mark it `(suggestion)`, also when the question is a follow-up inside another answer; the user replaces it with their own.
- **Do not assume authorship.** `git shortlog -sn HEAD` lists names, not people: skip bots, and treat similar names as possibly the same person. If someone else really contributed, write the answers about the project ("the API uses…") and remind the user to separate what they did. Keep names and e-mails out of the guides.
- **General concepts come from a primary source** (official docs, an RFC), with a link. Without web access, say in the final message that this part came from memory.

The guides go into git, which may be public: do not copy secrets, personal data or the steps to exploit a flaw. If you find such a flaw, tell the user in the conversation.

## Updating

The `codebase-study:` line holds the studied commit. Run `git diff --stat <commit>..HEAD`, reread only what changed, fix the affected choices and replace the commit. Keep the language the guides are in, unless the user asks for another. If they lack the English names of technical terms, add them to the terms table and to the entries you touch. What the user wrote or confirmed by hand stays: if the code contradicts it, leave that whole entry or answer as it is, follow-ups included, and ask, offering a new version in their words. A choice that left the code leaves the guide, unless the change itself makes a good answer ("we started with X and moved to Y because…").

## Final message

Do not commit. In a few lines, say:

- which files you created and where to start reading;
- **the inferred reasons and the suggestions, numbered**, for the user to confirm or correct. When they answer, replace the text and remove the mark;
- where docs and code disagree, and what was left out;
- that `practice` starts a mock interview.
