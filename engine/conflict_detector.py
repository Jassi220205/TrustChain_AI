
def detect_conflicts(claim_amount, evidence):
    conflicts = []

    for item in evidence:
        if item["type"] == "receipt_amount":
            if float(item["value"]) != float(claim_amount):
                conflicts.append({
                    "field": "amount",
                    "claimed_value": claim_amount,
                    "evidence_value": item["value"],
                    "source": item["source"],
                    "description": "Claimed amount differs from receipt amount."
                })

    return conflicts
