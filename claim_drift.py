import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set


EVIDENCE_STRENGTHS = {
    "unsupported",
    "self-attested",
    "artifact-backed",
    "externally corroborated",
    "live-demonstrable",
}

CONFIDENT_TERMS = {
    "approved",
    "certified",
    "complete",
    "confirmed",
    "guaranteed",
    "proven",
    "ready",
    "safe",
    "validated",
    "will",
}

PROOF_TERMS = {
    "prove",
    "proves",
    "proved",
    "proof",
    "proven",
    "validates",
    "validated",
    "verified",
    "confirmed",
}

BROAD_SCOPE_TERMS = {
    "approved",
    "clinical",
    "compliant",
    "compliance",
    "deployment",
    "enterprise",
    "financial",
    "hospital",
    "hospitals",
    "legal",
    "medical",
    "patient",
    "production",
    "regulated",
    "safe",
    "safety",
    "teams",
}

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "our",
    "the",
    "this",
    "to",
    "we",
    "with",
}


@dataclass
class Claim:
    text: str
    line: int


@dataclass
class EvidenceNote:
    label: str
    text: str
    strength: str
    evidence_type: str = ""
    scope_supported: str = ""
    limitations: str = ""
    corroboration_status: str = ""

    @property
    def tokens(self) -> Set[str]:
        return _tokens(" ".join([self.label, self.text, self.scope_supported, self.limitations]))

    def summary(self) -> str:
        parts = [self.label] if self.label else []
        if self.evidence_type:
            parts.append(f"type: {self.evidence_type}")
        if self.scope_supported:
            parts.append(f"scope: {self.scope_supported}")
        if self.limitations:
            parts.append(f"limitations: {self.limitations}")
        if self.corroboration_status:
            parts.append(f"corroboration: {self.corroboration_status}")
        return "; ".join(parts) if parts else self.text


def analyze_drift(before_text: str, after_text: str, evidence_text: str = "") -> Dict[str, object]:
    before_claims = extract_claims(before_text)
    after_claims = extract_claims(after_text)
    evidence_notes = parse_evidence_notes(evidence_text)
    drifts = []

    for after_claim in after_claims:
        before_claim = match_before_claim(after_claim, before_claims)
        evidence = match_evidence(after_claim.text, evidence_notes)
        drift_type = classify_drift(before_claim.text if before_claim else "", after_claim.text)
        risk_flag = classify_risk(drift_type, after_claim.text, evidence)
        drifts.append(
            {
                "before_line": before_claim.line if before_claim else "",
                "after_line": after_claim.line,
                "before_claim": before_claim.text if before_claim else "No close prior claim found.",
                "after_claim": after_claim.text,
                "drift_type": ", ".join(drift_type) if drift_type else "unchanged_or_safer",
                "risk_flag": ", ".join(risk_flag) if risk_flag else "none",
                "evidence_note": evidence.summary() if evidence else "No matching evidence note found.",
                "suggested_bounded_wording": suggest_bounded_wording(after_claim.text, evidence),
                "next_verification_step": next_verification_step(risk_flag, evidence),
            }
        )

    return {
        "before_claims": before_claims,
        "after_claims": after_claims,
        "drifts": drifts,
    }


def extract_claims(text: str) -> List[Claim]:
    claims: List[Claim] = []
    in_fence = False
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence or _skip_markdown_line(stripped):
            continue
        content = re.sub(r"^[-*]\s+", "", stripped)
        for sentence in _split_sentences(content):
            if _looks_like_claim(sentence):
                claims.append(Claim(sentence, line_number))
    return claims


def parse_evidence_notes(text: str) -> List[EvidenceNote]:
    notes: List[EvidenceNote] = []
    current: Optional[Dict[str, str]] = None

    def flush() -> None:
        nonlocal current
        if not current:
            return
        notes.append(_structured_note(current))
        current = None

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith("## evidence:"):
            flush()
            current = {"label": stripped.split(":", 1)[1].strip()}
            continue
        if current is None:
            continue
        field_line = re.sub(r"^[-*]\s+", "", stripped)
        if ":" in field_line:
            key, value = field_line.split(":", 1)
            current[_field_key(key)] = value.strip()
    flush()
    return notes


def match_before_claim(after_claim: Claim, before_claims: Iterable[Claim]) -> Optional[Claim]:
    after_tokens = _tokens(after_claim.text)
    best_claim = None
    best_score = 0
    for claim in before_claims:
        score = len(after_tokens & _tokens(claim.text))
        if score > best_score:
            best_claim = claim
            best_score = score
    if best_score == 0 and before_claims:
        return list(before_claims)[0]
    return best_claim


def match_evidence(claim: str, notes: Iterable[EvidenceNote]) -> Optional[EvidenceNote]:
    claim_tokens = _tokens(claim)
    best_note = None
    best_score = 0.0
    for note in notes:
        score = (
            3.0 * len(claim_tokens & _tokens(note.label))
            + 2.0 * len(claim_tokens & _tokens(note.scope_supported))
            + 0.5 * len(claim_tokens & note.tokens)
        )
        if score > best_score:
            best_note = note
            best_score = score
    return best_note if best_score >= 0.5 else None


def classify_drift(before_claim: str, after_claim: str) -> List[str]:
    before_lower = before_claim.lower()
    after_lower = after_claim.lower()
    drifts: List[str] = []

    if _count_terms(after_lower, CONFIDENT_TERMS) > _count_terms(before_lower, CONFIDENT_TERMS):
        drifts.append("confidence_escalation")
    if _count_terms(after_lower, BROAD_SCOPE_TERMS) > _count_terms(before_lower, BROAD_SCOPE_TERMS):
        drifts.append("scope_expansion")
    if _count_terms(after_lower, PROOF_TERMS) > _count_terms(before_lower, PROOF_TERMS):
        drifts.append("proof_language_added")
    if not drifts and after_claim != before_claim:
        drifts.append("wording_changed")
    return drifts


def classify_risk(drift_type: List[str], after_claim: str, evidence: Optional[EvidenceNote]) -> List[str]:
    risks: List[str] = []
    if "proof_language_added" in drift_type or "confidence_escalation" in drift_type:
        risks.append("proofwashing")
    if "scope_expansion" in drift_type:
        risks.append("evidence_gap")
        risks.append("scope_mismatch")
    if evidence and evidence.strength in {"unsupported", "self-attested"} and risks:
        risks.append("weak_evidence")
    if evidence and evidence.strength == "artifact-backed" and _evidence_is_limited(evidence) and _contains_term(after_claim.lower(), BROAD_SCOPE_TERMS):
        if "evidence_gap" not in risks:
            risks.append("evidence_gap")
        if "scope_mismatch" not in risks:
            risks.append("scope_mismatch")
    return _dedupe(risks)


def suggest_bounded_wording(claim: str, evidence: Optional[EvidenceNote]) -> str:
    if evidence and evidence.scope_supported:
        unsupported_scope = _unsupported_scope(claim)
        return f"{_sentence_from_scope(evidence.scope_supported)} is supported by the available evidence. This does not establish {unsupported_scope}."
    return f"Treat this as a changed claim until supporting evidence is added: {claim.rstrip('.')}."


def next_verification_step(risks: List[str], evidence: Optional[EvidenceNote]) -> str:
    if "evidence_gap" in risks or "proofwashing" in risks:
        return "Add new evidence for the stronger claim or keep the narrower prior wording."
    if evidence:
        return "Keep the evidence scope visible when revising the claim."
    return "Add evidence notes before relying on the changed claim."


def render_markdown(review: Dict[str, object]) -> str:
    rows = [
        "# Claim Drift Review",
        "",
        "## Drift Table",
        "",
        "| before line | after line | before claim | after claim | drift type | risk flag | evidence note | suggested bounded wording | next verification step |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    for drift in review["drifts"]:
        rows.append(
            "| "
            + " | ".join(
                _escape_table(str(drift[key]))
                for key in (
                    "before_line",
                    "after_line",
                    "before_claim",
                    "after_claim",
                    "drift_type",
                    "risk_flag",
                    "evidence_note",
                    "suggested_bounded_wording",
                    "next_verification_step",
                )
            )
            + " |"
        )

    rows.extend(
        [
            "",
            "## Boundary Note",
            "",
            "This review uses local heuristics. It can surface possible confidence, scope, and proof-language drift, but it does not prove that either draft is true or false.",
            "",
        ]
    )
    return "\n".join(rows)


def _structured_note(fields: Dict[str, str]) -> EvidenceNote:
    strength = fields.get("evidence_strength", fields.get("strength", "self-attested")).lower()
    text = " ".join(value for value in fields.values() if value)
    return EvidenceNote(
        label=fields.get("label", ""),
        text=text,
        strength=strength if strength in EVIDENCE_STRENGTHS else "self-attested",
        evidence_type=fields.get("evidence_type", ""),
        scope_supported=fields.get("scope_supported", ""),
        limitations=fields.get("limitations", ""),
        corroboration_status=fields.get("corroboration_status", ""),
    )


def _skip_markdown_line(stripped: str) -> bool:
    if not stripped:
        return True
    if re.match(r"^#{1,6}\s+", stripped):
        return True
    if stripped.startswith("|") or stripped.startswith(">"):
        return True
    if _is_section_label(stripped):
        return True
    field_line = re.sub(r"^[-*]\s+", "", stripped).lower()
    return field_line.startswith(
        (
            "evidence strength:",
            "evidence type:",
            "scope supported:",
            "limitations:",
            "corroboration status:",
        )
    )


def _is_section_label(stripped: str) -> bool:
    return stripped.endswith(":") and len(stripped.rstrip(":").split()) <= 8


def _looks_like_claim(sentence: str) -> bool:
    return len(sentence.split()) >= 4 and bool(re.search(r"[A-Za-z]", sentence))


def _split_sentences(text: str) -> List[str]:
    return [piece.strip() for piece in re.split(r"(?<=[.!?])\s+", text) if piece.strip()]


def _tokens(text: str) -> Set[str]:
    return {
        _token_root(token)
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    }


def _token_root(token: str) -> str:
    if len(token) > 4 and token.endswith("s"):
        return token[:-1]
    return token


def _count_terms(text: str, terms: Set[str]) -> int:
    return sum(1 for term in terms if _contains_term(text, {term}))


def _contains_term(text: str, terms: Set[str]) -> bool:
    for term in terms:
        if re.search(rf"\b{re.escape(term)}\b", text):
            return True
    return False


def _evidence_is_limited(evidence: EvidenceNote) -> bool:
    combined = " ".join([evidence.evidence_type, evidence.scope_supported, evidence.limitations, evidence.corroboration_status]).lower()
    return any(term in combined for term in ("local", "demo", "sample", "none", "no external", "no production", "checklist"))


def _unsupported_scope(claim: str) -> str:
    lower = claim.lower()
    if any(term in lower for term in ("medical", "clinical", "hospital", "patient", "safe", "safety")):
        return "medical or clinical safety"
    if "financial" in lower or "legal" in lower or "compliant" in lower or "compliance" in lower:
        return "legal or financial reliability"
    if "production" in lower or "deployment" in lower:
        return "production or deployment readiness"
    if "enterprise" in lower or "teams" in lower:
        return "enterprise or organization-wide readiness"
    return "the broader claim"


def _sentence_from_scope(scope: str) -> str:
    stripped = scope.strip().rstrip(".")
    if not stripped:
        return "The narrower evidence scope"
    first_word = stripped.split()[0].lower()
    if first_word in {"one", "the", "this", "that", "these", "those"}:
        return stripped[0].upper() + stripped[1:]
    article = "An" if stripped[:1].lower() in {"a", "e", "i", "o", "u"} else "A"
    return f"{article} {stripped}"


def _escape_table(value: str) -> str:
    return value.replace("\n", " ").replace("|", "\\|")


def _field_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def _dedupe(values: List[str]) -> List[str]:
    seen = set()
    result = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result
