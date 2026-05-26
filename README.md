# Claim Drift

AI-polished drafts can get stronger without getting truer. Claim Drift is a small local instrument for reviewing how public claims change between versions.

The category is claim-drift review.

It answers one narrow question:

> Did the claim become more confident, broader, or more proof-like without matching evidence?

## What It Looks For

Claim Drift compares a `before` draft and an `after` draft, then produces a review-only table.

It is designed to surface:

- `confidence_escalation`
- `scope_expansion`
- `proof_language_added`
- `evidence_gap`
- `scope_mismatch`
- possible `proofwashing`
- suggested bounded wording for human review
- next verification steps

The working rule is simple: proof before claim, boundary before scale, review before release.

## What It Does Not Do

Claim Drift is not a verifier, fact-checker, fraud detector, certification system, compliance system, legal reviewer, medical safety tool, or truth oracle.

It does not prove either draft is true or false. It does not browse the web, inspect external sources, validate artifacts, or decide what you should publish.

It is a heuristic review aid. The output is a prompt for human judgment.

## Where It Fits

Claim Drift sits beside Humility Engine as an adjacent claim-review utility.

- Humility Engine asks: “Does this draft overstate the evidence?”
- Claim Drift asks: “Did this claim become stronger between drafts?”

## Quick Demo

```bash
python3 run.py examples/scenarios/portfolio_before.md examples/scenarios/portfolio_after.md \
  --evidence examples/scenarios/portfolio_evidence.md \
  --output examples/reviews/portfolio_drift_review.md \
  --review-only
```

## Synthetic Demo Scenarios

- `examples/scenarios/portfolio_before.md`
- `examples/scenarios/portfolio_after.md`
- `examples/scenarios/org_readiness_before.md`
- `examples/scenarios/org_readiness_after.md`
- `examples/scenarios/medical_safety_before.md`
- `examples/scenarios/medical_safety_after.md`

Generated review-only outputs:

- `examples/reviews/portfolio_drift_review.md`
- `examples/reviews/org_readiness_drift_review.md`
- `examples/reviews/medical_safety_drift_review.md`

## Run Your Own Draft Pair

```bash
python3 run.py before.md after.md --evidence evidence.md --output review.md --review-only
```

The tool does not rewrite either source file. Read the drift table and revise manually.

## Drift Table Schema

| field | meaning |
| --- | --- |
| before line | Source line of the closest prior claim. |
| after line | Source line of the changed/new claim. |
| before claim | Closest claim from the earlier draft. |
| after claim | Claim from the later draft. |
| drift type | Confidence, scope, proof-language, or wording movement. |
| risk flag | Possible proofwashing, evidence gap, or weak evidence. |
| evidence note | Best matching structured evidence note. |
| suggested bounded wording | Narrower claim language for manual review. |
| next verification step | What evidence or wording change should happen next. |

## Tests

```bash
python3 -m unittest discover -s tests
```
