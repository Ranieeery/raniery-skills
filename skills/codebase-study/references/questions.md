# Interview questions

`interview.md` trains two things: answering with the conclusion first, and surviving the next question. Answers stay collapsed so the user can try before reading.

## Which questions to ask

Start from the choices, the pitfalls and the flows. Mix the types; a list of nothing but "why X?" trains a single answer.

| Type | Example | What it reveals |
|---|---|---|
| Overview | Explain the project in two minutes | Whether they can pick what matters |
| Decision | Why reserve stock only at checkout? | Whether they had an alternative in mind |
| Flow | What happens between clicking pay and getting the e-mail? | Whether they know the whole path |
| Failure | What if the webhook arrives twice? | Whether they thought about the bad case |
| Scale | With 100 times more orders, what breaks first? | Whether they know the bottleneck |
| Debugging | Stock went negative. Where do you start? | Whether they can investigate |
| Self-critique | What would you do differently? | Whether they see the weak spots |
| Concept | What does the isolation level change here? | Whether they understand what they use |

- **Defend:** every type except concept. Overview and self-critique are mandatory, because almost every interview has both.
- **Concepts:** ask the question the way the market does, without mentioning the project; the answer explains the concept and uses the code as the example. Also say when **not** to use it.
- **Both:** two separate sections, one about the project and one about concepts.

Write 12 to 25 questions for a whole project, 6 to 10 for one area, most likely first. Include the uncomfortable ones: the untested part, the big dependency for a small use, the complexity the project's size does not call for.

## Format

```markdown
### What if the payment webhook arrives twice?

*Failure · mid-level*

<details>
<summary>Answer</summary>

**Short answer:** the second call does nothing. The event id is a unique key, and the order is saved in the same transaction as it.

**Evidence:** `src/payments/webhook.ts` (`processEvent`)

**If they push:** *what if it crashes between saving and responding?* The provider retries, hits the unique key and gets a 200.

**Weak answer:** "the provider guarantees it arrives only once". It guarantees at least once.

**Study:** [Idempotent webhook](payments.md#idempotent-webhook)

</details>
```

The blank lines inside `<details>` are required: without them GitHub shows raw Markdown.

- **Level:** junior (what it is and how it works), mid-level (why, and what can fail), senior (cost, scale, what they would change).
- **Short answer:** what one says in 30 seconds, 2 to 4 sentences, in spoken language. The conclusion comes in the first. In another language, the key technical term has its English name in parentheses.
- **Evidence:** what the user would open on screen to show it. Not needed for an overview, or for a concept the code only illustrates.
- **If they push:** the likely next question, answered. This is where the interview is decided.
- **Weak answer:** optional. The one that sounds right and gives away that it was memorized, and why.
- **Study:** link to the entry or the source.

Two marks stay until the user confirms: `(inferred)`, on an answer that rests on an unrecorded reason, and `(suggestion)`, on one about opinion or experience, as in `**Short answer (suggestion):**` for every self-critique.

## Weak spots

Close the file with a section on weak spots and what to do about them: 3 to 6 real limitations, each with the evidence in the code, why it is acceptable today and the next step. Someone who knows their own limits is more convincing than someone who says everything is fine. An exploitable security flaw does not go here: tell the user in the conversation.
