import unittest

from claim_drift import analyze_drift, extract_claims, render_markdown


BEFORE = """# Draft

The platform demo runs on sample prompts.

The checklist covers basic review steps.
"""

AFTER = """# Draft

The platform is production-ready and proven for teams.

The checklist proves the workflow is compliant for financial review.
"""

EVIDENCE = """# Evidence

## Evidence: local demo
- evidence strength: artifact-backed
- evidence type: local output
- scope supported: local demo run on sample prompts
- limitations: no production deployment; no external users
- corroboration status: none

## Evidence: checklist
- evidence strength: artifact-backed
- evidence type: local checklist
- scope supported: internal checklist completed against a demo environment
- limitations: no third-party audit; no legal review; no financial compliance review
- corroboration status: none
"""


class ClaimDriftTests(unittest.TestCase):
    def test_analyze_drift_flags_confidence_scope_and_proof_language(self):
        review = analyze_drift(BEFORE, AFTER, EVIDENCE)

        self.assertEqual(len(review["drifts"]), 2)

        first = review["drifts"][0]
        self.assertIn("confidence_escalation", first["drift_type"])
        self.assertIn("scope_expansion", first["drift_type"])
        self.assertIn("proof_language_added", first["drift_type"])
        self.assertIn("proofwashing", first["risk_flag"])
        self.assertIn("evidence_gap", first["risk_flag"])
        self.assertIn("scope_mismatch", first["risk_flag"])
        self.assertIn("local demo run on sample prompts", first["suggested_bounded_wording"])

        second = review["drifts"][1]
        self.assertIn("proof_language_added", second["drift_type"])
        self.assertIn("scope_expansion", second["drift_type"])
        self.assertIn("proofwashing", second["risk_flag"])
        self.assertIn("scope_mismatch", second["risk_flag"])
        self.assertIn("legal or financial reliability", second["suggested_bounded_wording"])

    def test_render_markdown_review_only_has_no_revised_draft(self):
        review = analyze_drift(BEFORE, AFTER, EVIDENCE)
        markdown = render_markdown(review)

        self.assertIn("| before line | after line | before claim | after claim | drift type | risk flag | evidence note | suggested bounded wording | next verification step |", markdown)
        self.assertIn("## Boundary Note", markdown)
        self.assertNotIn("## Revised Draft", markdown)

    def test_new_claim_without_overlap_is_not_matched_to_unrelated_prior_claim(self):
        review = analyze_drift(
            "The local parser handles two sample files.",
            "Clinical safety is certified for hospital patients.",
            "",
        )

        self.assertEqual(review["drifts"][0]["before_line"], "")
        self.assertEqual(review["drifts"][0]["before_claim"], "No close prior claim found.")
        self.assertIn("confidence_escalation", review["drifts"][0]["drift_type"])
        self.assertIn("scope_mismatch", review["drifts"][0]["risk_flag"])

    def test_markdown_structures_are_skipped(self):
        text = """# Heading should be skipped

Real claim becomes stronger.

```markdown
Code block claim is production-ready.
```

| claim | note |
| --- | --- |
| Table claim proves readiness. | no |

> Blockquote claim proves readiness.
"""
        claims = extract_claims(text)

        self.assertEqual([claim.text for claim in claims], ["Real claim becomes stronger."])
        self.assertEqual(claims[0].line, 3)


if __name__ == "__main__":
    unittest.main()
