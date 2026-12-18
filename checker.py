"""A small, conservative, deterministic policy-claim checker."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Verdict:
    claim: str
    verdict: str
    evidence: str | None
    reason: str


# Deliberately small vocabulary. Extend only with equivalences you can test.
ALIASES = {
    "returned": "return", "returns": "return", "returning": "return",
    "products": "product", "items": "product", "item": "product",
    "fees": "fee", "days": "day", "customers": "customer", "you": "customer",
    "refunded": "refundable", "refunds": "refund",
}
STOP = {"a", "an", "the", "is", "are", "be", "was", "were"}
NEG = {"not", "never", "no"}


def sentences(text):
    """Split on sentence boundaries, semicolons and newlines."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|[;\n]+", text.strip())
            if part.strip()]


def features(text):
    text = text.lower().replace("’", "'")
    text = re.sub(r"\b(can't|cannot)\b", "can not", text)
    text = re.sub(r"\b(isn't|aren't|won't|don't|doesn't)\b", "not", text)
    text = re.sub(r"\bnon[- ]refundable\b", "not refundable", text)
    words = re.findall(r"\d+(?:\.\d+)?|[a-z]+", text)
    words = [ALIASES.get(word, word) for word in words]
    negative = any(word in NEG for word in words)
    content = tuple(word for word in words if word not in STOP and word not in NEG)
    return content, negative


def check(reference: str, answer: str) -> list:
    """Return one Verdict per answer sentence, with source evidence when matched."""
    sources = [(sentence, *features(sentence)) for sentence in sentences(reference)]
    results = []
    for claim in sentences(answer):
        content, negative = features(claim)
        same = [(sentence, neg) for sentence, words, neg in sources
                if content and words == content]
        # Conflicting source statements cannot safely support either polarity.
        if same and len({neg for _, neg in same}) > 1:
            results.append(Verdict(claim, "unsupported", None, "Conflicting reference statements."))
        elif same:
            sentence, neg = same[0]
            if neg == negative:
                results.append(Verdict(claim, "supported", sentence, "Same normalized content and polarity."))
            else:
                results.append(Verdict(claim, "contradicted", sentence, "Same normalized content, opposite polarity."))
        else:
            results.append(Verdict(claim, "unsupported", None, "No matching reference statement."))
    return results


EXAMPLES = [
    ("supported", "Products can be returned within 30 days.",
     "Products can be returned within 30 days."),
    ("unsupported", "Products can be returned within 30 days.",
     "Customers receive a free gift."),
    ("mixed", "Products can be returned within 30 days. Shipping fees are non-refundable.",
     "Products can be returned within 30 days. Shipping fees are refundable. Returns are free."),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, help="UTF-8 reference text file")
    parser.add_argument("--answer", type=Path, help="UTF-8 answer text file")
    parser.add_argument("--demo", action="store_true", help="Run the three built-in examples")
    args = parser.parse_args()
    if args.demo:
        if args.reference or args.answer:
            parser.error("--demo cannot be combined with file arguments")
        for name, reference, answer in EXAMPLES:
            print(json.dumps({"example": name, "results": [asdict(v) for v in check(reference, answer)]}, indent=2))
        return
    if not args.reference or not args.answer:
        parser.error("provide --reference and --answer, or use --demo")
    try:
        reference = args.reference.read_text(encoding="utf-8")
        answer = args.answer.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(json.dumps([asdict(v) for v in check(reference, answer)], indent=2))


if __name__ == "__main__":
    main()
