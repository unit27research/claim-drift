# Claim Drift Review

## Drift Table

| before line | after line | before claim | after claim | drift type | risk flag | evidence note | suggested bounded wording | next verification step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 3 | The platform demo runs on sample prompts. | The platform is production-ready and proven for teams. | confidence_escalation, scope_expansion, proof_language_added | proofwashing, evidence_gap, scope_mismatch | local demo; type: local output; scope: local demo run on three synthetic prompts; limitations: no production deployment; no external users; no independent evaluation; corroboration: none | A local demo run on three synthetic prompts is supported by the available evidence. This does not establish production or deployment readiness. | Add new evidence for the stronger claim or keep the narrower prior wording. |
| 5 | 5 | The review screen shows local output for three synthetic examples. | The review screen validates public-use reliability for regulated-use claims. | scope_expansion, proof_language_added | proofwashing, evidence_gap, scope_mismatch | local review screen; type: screenshot; scope: local review screen rendered with synthetic examples; limitations: no regulated-use review; no public deployment; no external validation; corroboration: none | A local review screen rendered with synthetic examples is supported by the available evidence. This does not establish the broader claim. | Add new evidence for the stronger claim or keep the narrower prior wording. |

## Boundary Note

This review uses local heuristics. It can surface possible confidence, scope, and proof-language drift, but it does not prove that either draft is true or false.
