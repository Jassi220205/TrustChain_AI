
def calculate_confidence(evidence, conflicts, missing, violations):
    score = 100.0

    # Reduce confidence for unverified evidence
    for item in evidence:
        if not item["verified"]:
            score -= 10

    # Reduce confidence for conflicting evidence
    score -= len(conflicts) * 20

    # Reduce confidence for missing information
    score -= len(missing) * 15

    # Reduce confidence for policy violations
    score -= len(violations) * 25

    return max(0, min(100, round(score, 2)))
