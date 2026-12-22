# Guide format

Write for someone who codes but does not know this project. Short sentences, real names from the code, the conclusion before the explanation. The examples below come from a made-up store: copy the shape, never the content, and translate the labels to the guides' language.

## `README.md`: the map

One screen and a half, in this order:

1. **The system in three sentences:** who it is for, what it does, what is hard about it.
2. **The parts:** a Mermaid diagram with 4 to 10 nodes and a table with what each part does and the folder it lives in.
3. **One or two flows** step by step, with the file for each step. This is the answer to "walk me through what happens when…".
4. **What to know by heart:** the 5 to 8 choices that define the project, one line each, linking to the full entry.
5. **Reading order** of the guides.
6. The last line, which is how the skill finds its own guides: `codebase-study: <short hash> · <focus> · <area, if any>`. Write the focus as `defend`, `concepts` or `both` in every language. If the map is not in a `README.md`, the line goes in the file that holds it.

## `<area>.md`: the choices

Split by the areas the project has (data, API, authentication, interface, delivery), not by a standard list. Open the guide with the **requirements that force the choices**, 2 to 5 items: without them, the reasons look like taste.

Each choice is one entry:

```markdown
### Stock is reserved at checkout, not in the cart

The item only leaves the stock when payment starts, and returns if payment does not finish within 15 minutes.

- **Where:** `src/checkout/reservation.ts` (`reserveItems`, `releaseExpired`)
- **Why:** most carts are abandoned, and reserving in them would lock up stock that never sells.
- **Tradeoff:** two people can see the last item, and one finds out at checkout that it is gone.
- **Alternatives:** reserve in the cart (better with plenty of stock and fast sales); do not reserve and refund (simple, but charges for something that does not exist).
- **When to change:** if impulse buying grows and losing items at checkout becomes a complaint.
```

- **Title:** states the choice, not the subject. "Session in a cookie", not "Authentication".
- **Where:** paths from the root and, in parentheses, the symbols. No line numbers, which go stale with the next commit.
- **Why:** the concrete problem the choice solves here. With no record in the repository, it becomes `**Why (inferred):**`, with the evidence.
- **Tradeoff:** what really got worse. Every choice has a cost; if you found none, you do not understand it yet.
- **Alternatives:** only those a reasonable person would pick, each with why it lost or when it would win.
- **When to change:** optional. The condition that topples the choice, which is what the interviewer asks next.

A choice deserves an entry when it had a real alternative and a consequence in the code. These do not: language conventions, a framework default nobody touched, the formatter. Aim for 5 to 12 entries per guide; past that, cut the ones that would change nothing if they were different.

## `pitfalls.md`

Behavior of the framework, database, host or browser that surprised someone and left a mark in the repository. This is material for "tell me about a hard bug".

```markdown
### Reservation released twice

- **Symptom:** stock ended up higher than the real count after a sales peak.
- **Cause:** two instances ran the cleanup at the same time, and both returned the item.
- **Fix:** the `UPDATE` only returns a reservation that is still open, and checks how many rows changed.
- **Evidence:** `src/checkout/reservation.test.ts` (`releases only once`)
```

The evidence can be a commit: cite the short hash.

## `terms.md`

Two tables, because they serve different purposes.

**Domain:** words that only make sense in this project or business. One sentence each.

**Technical:** what is worth being able to name in the interview. Only terms the code actually uses.

```markdown
| Term | What it is | Here | What they tend to ask |
| --- | --- | --- | --- |
| Idempotency | Repeating a request gives the same result as making it once | `src/payments/webhook.ts` ignores an event it has seen | How do you guarantee it if the client retries on timeout? |
```

In a guide written in another language, the first column always has both names, the translated one and the English in parentheses: `Condição de corrida (race condition)`. This table is where the user learns the vocabulary, so include every technical term the other guides give in English.

Define a term by what it **is**, not by what it improves. If the team uses one word and the market another, give both: the user has to recognize the interviewer's. With the *concepts* focus, terms that support more than one entry also get a paragraph of their own below the table, with a link to the source.
