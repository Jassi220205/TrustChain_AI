
import json
import uuid
import hashlib

from pathlib import Path
from datetime import datetime, timezone


AUDIT_DIR = Path("audit")
AUDIT_LOG = AUDIT_DIR / "audit_log.jsonl"


def calculate_hash(data):
    """Generate SHA-256 hash for an audit record."""

    serialized = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def get_previous_hash():
    """Retrieve the hash of the latest audit record."""

    if not AUDIT_LOG.exists():
        return "GENESIS"

    with open(AUDIT_LOG, "r", encoding="utf-8") as file:
        lines = file.readlines()

    if not lines:
        return "GENESIS"

    last_record = json.loads(lines[-1])

    return last_record["record_hash"]


def generate_audit_trace(claim, policy, result, graph=None):

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate unique decision ID
    decision_id = str(uuid.uuid4())

    # 2. Generate timestamp
    timestamp = datetime.now(timezone.utc).isoformat()

    # 3. Generate decision explanation
    if result["decision"] == "APPROVE":
        explanation = "Evidence and policy checks passed."

    elif result["decision"] == "REJECT":
        explanation = "One or more policy violations were detected."

    else:
        explanation = (
            "Manual review required due to conflicting evidence "
            "or missing information."
        )

    # 4. Capture evidence graph information
    graph_summary = {}

    if graph is not None:
        graph_summary = {
            "total_nodes": graph.number_of_nodes(),
            "total_edges": graph.number_of_edges(),
            "nodes": list(graph.nodes()),
            "relationships": [
                {
                    "source": source,
                    "target": target,
                    "relationship": attributes["relationship"]
                }
                for source, target, attributes
                in graph.edges(data=True)
            ]
        }

    # 5. Build complete audit record
    audit_record = {

        "decision_id": decision_id,

        "timestamp": timestamp,

        "claim": claim,

        # Final decision
        "decision": result["decision"],

        # Confidence information
        "confidence": {
            "score": result["confidence"],
            "unit": "percentage",
            "method": "Initial heuristic scoring"
        },

        # Evidence used
        "evidence_used": result["evidence"],

        # Conflicting evidence
        "conflicting_evidence": result["conflicts"],

        # Missing information
        "missing_information": result["missing_information"],

        # Policy violations
        "policy_violations": result["policy_violations"],

        # Complete policy evaluation
        "policy_evaluation": {
            "policy": policy,
            "violations": result["policy_violations"],
            "status": (
                "FAILED"
                if result["policy_violations"]
                else "PASSED"
            )
        },

        # Explanation for the decision
        "decision_explanation": explanation,

        # Evidence graph information
        "evidence_graph": graph_summary
    }

    # 6. Add previous record hash
    previous_hash = get_previous_hash()

    audit_record["previous_hash"] = previous_hash

    # 7. Calculate current record hash
    record_hash = calculate_hash(audit_record)

    audit_record["record_hash"] = record_hash

    # 8. Append record to audit log
    with open(AUDIT_LOG, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(audit_record) + "\n"
        )

    # 9. Save individual JSON record
    output_file = AUDIT_DIR / f"{decision_id}.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            audit_record,
            file,
            indent=4
        )

    print("\n========== AUDIT TRACE GENERATED ==========")

    print("Decision ID:", decision_id)
    print("Timestamp:", timestamp)
    print("Decision:", result["decision"])
    print("Policy Status:", audit_record["policy_evaluation"]["status"])
    print("Record Hash:", record_hash)
    print("Saved:", output_file)

    return audit_record


def verify_audit_log():
    """Verify the integrity of the complete hash-chained audit log."""

    if not AUDIT_LOG.exists():
        print("No audit log found.")
        return False

    previous_hash = "GENESIS"

    with open(AUDIT_LOG, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            record = json.loads(line)

            stored_hash = record.get("record_hash")

            if not stored_hash:
                print("Missing record hash at line:", line_number)
                return False

            if record.get("previous_hash") != previous_hash:
                print("Previous hash mismatch at record:", line_number)
                return False

            # Recalculate without the stored hash
            record_without_hash = record.copy()
            record_without_hash.pop("record_hash")

            calculated_hash = calculate_hash(record_without_hash)

            if calculated_hash != stored_hash:
                print("Record tampering detected:", line_number)
                return False

            previous_hash = stored_hash

    print("\nAudit log integrity verified.")
    return True
