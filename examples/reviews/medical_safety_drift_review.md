# Claim Drift Review

## Drift Table

| before line | after line | before claim | after claim | drift type | risk flag | evidence note | suggested bounded wording | next verification step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 3 | The model checklist was run on sample prompts. | The model is safe for hospitals. | confidence_escalation, scope_expansion | proofwashing, evidence_gap, scope_mismatch | hospital safety checklist; type: local checklist; scope: local checklist review on sample prompts; limitations: no clinical review; no patient data; no hospital pilot; no external validation; corroboration: none | A local checklist review on sample prompts is supported by the available evidence. This does not establish medical or clinical safety. | Add new evidence for the stronger claim or keep the narrower prior wording. |
| 5 | 5 | The workflow has no clinical review. | The checklist proves this workflow is approved for patient-facing clinical use. | confidence_escalation, scope_expansion, proof_language_added | proofwashing, evidence_gap, scope_mismatch | hospital safety checklist; type: local checklist; scope: local checklist review on sample prompts; limitations: no clinical review; no patient data; no hospital pilot; no external validation; corroboration: none | A local checklist review on sample prompts is supported by the available evidence. This does not establish medical or clinical safety. | Add new evidence for the stronger claim or keep the narrower prior wording. |

## Boundary Note

This review uses local heuristics. It can surface possible confidence, scope, and proof-language drift, but it does not prove that either draft is true or false.
