
def process_evidence(evidence_list):
    processed = []

    for evidence in evidence_list:
        item = {
            "id": evidence["id"],
            "type": evidence["type"],
            "value": evidence["value"],
            "source": evidence["source"],
            "verified": evidence.get("verified", False),
            "reliability": evidence.get("reliability", 0.5)
        }

        processed.append(item)

    return processed
