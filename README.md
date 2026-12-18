# Grounded or not

A small, dependency-free Python checker for support answers against a policy.
It reports a verdict and, when matched, the exact reference sentence used as evidence.

## Run

Python 3.9 or newer is required. From this directory, run the examples with

```sh
python3 checker.py --demo
```

Run the tests with

```sh
python3 -m unittest -v
```

To check your own UTF-8 text files

```sh
python3 checker.py --reference policy.txt --answer answer.txt
```

The file mode prints a JSON array. You can also import `check(reference, answer)` from
`checker` to get a list of `Verdict` objects.

## What the verdicts mean

| Verdict | Meaning |
| --- | --- |
| supported | A reference sentence has the same normalized words and polarity. |
| contradicted | The same normalized words appear with opposite polarity. |
| unsupported | No match was found, or matching reference statements conflict. |

The three built-in examples cover a supported answer, an unsupported answer,
and a mixed answer containing a contradiction.

## How it works

The checker splits text at sentence endings, semicolons and newlines. It lowercases
words, removes a small set of articles and linking verbs, normalizes a few word
forms, and compares the remaining words in order. It tracks explicit negation
separately. Numbers and modal verbs remain in the comparison. A changed number
therefore produces an unsupported verdict.

This is a deliberately conservative baseline for simple English policy sentences.
A sentence is treated as one claim, so multiple claims joined by “and” may receive
one verdict. It does not understand general paraphrases, pronouns, exceptions,
negation scope, or meaning across sentences. Removing articles and linking verbs
can also produce false matches. For example, “not all returns are free” can be
mistaken for “all returns are not free.” Unsupported means the checker found no
match, not that the claim is false. Do not use this as an automatic approval gate.

## What I would change next

I would replace sentence-level matching with claim extraction and an entailment
model, then evaluate it on a labeled set of real policy/answer pairs. In particular,
I would measure false approvals on exceptions and negation before trusting it
with customer-facing decisions.
