
from engine.evidence_processor import process_evidence
from engine.conflict_detector import detect_conflicts
from engine.policy_validator import validate_policy
from engine.confidence_engine import calculate_confidence


def make_decision(claim, evidence_list, policy):

    # 1. Process evidence
    evidence = process_evidence(evidence_list)

    # 2. Detect conflicting evidence
    conflicts = detect_conflicts(
        claim["amount"],
        evidence
    )

    # 3. Validate company policy
    violations, missing = validate_policy(
        claim,
        policy
    )

    # 4. Calculate confidence
    confidence = calculate_confidence(
        evidence,
        conflicts,
        missing,
        violations
    )

    # 5. Make final decision
    if violations:
        decision = "REJECT"

    elif conflicts or missing:
        decision = "REVIEW"

    else:
        decision = "APPROVE"

    # 6. Generate decision output
    result = {
        "decision": decision,
        "confidence": confidence,
        "evidence": evidence,
        "conflicts": conflicts,
        "missing_information": missing,
        "policy_violations": violations
    }

    return result
