
import networkx as nx


def build_evidence_graph(claim, evidence, policy, result):

    graph = nx.DiGraph()

    # 1. Add claim node
    claim_id = claim["claim_id"]

    graph.add_node(
        claim_id,
        node_type="CLAIM",
        label=f"Claim: Rs.{claim['amount']}",
        amount=float(claim["amount"])
    )

    # 2. Add evidence and source nodes
    for item in evidence:

        evidence_id = item["id"]
        source_id = f"SOURCE_{evidence_id}"

        graph.add_node(
            evidence_id,
            node_type="EVIDENCE",
            label=f"{item['type']}: {item['value']}",
            value=str(item["value"]),
            verified=str(item["verified"]),
            reliability=float(item["reliability"])
        )

        graph.add_node(
            source_id,
            node_type="SOURCE",
            label=item["source"],
            name=item["source"]
        )

        graph.add_edge(
            claim_id,
            evidence_id,
            relationship="SUPPORTED_OR_CONTRADICTED_BY"
        )

        graph.add_edge(
            evidence_id,
            source_id,
            relationship="OBTAINED_FROM"
        )

    # 3. Add policy node
    policy_id = "POLICY_001"

    graph.add_node(
        policy_id,
        node_type="POLICY",
        label=f"Maximum: Rs.{policy['maximum_amount']}",
        maximum_amount=float(policy["maximum_amount"])
    )

    graph.add_edge(
        claim_id,
        policy_id,
        relationship="EVALUATED_AGAINST"
    )

    # 4. Add conflict nodes
    for index, conflict in enumerate(result["conflicts"]):

        conflict_id = f"CONFLICT_{index + 1}"

        graph.add_node(
            conflict_id,
            node_type="CONFLICT",
            label="Amount discrepancy",
            description=conflict["description"]
        )

        graph.add_edge(
            claim_id,
            conflict_id,
            relationship="HAS_CONFLICT"
        )

        for item in evidence:
            if item["source"] == conflict["source"]:
                graph.add_edge(
                    item["id"],
                    conflict_id,
                    relationship="CONTRADICTS_CLAIM"
                )

    # 5. Add missing-information nodes
    for index, missing in enumerate(result["missing_information"]):

        missing_id = f"MISSING_{index + 1}"

        graph.add_node(
            missing_id,
            node_type="MISSING_INFORMATION",
            label=missing["field"],
            description=missing["description"]
        )

        graph.add_edge(
            claim_id,
            missing_id,
            relationship="MISSING_REQUIREMENT"
        )

    # 6. Add final decision node
    decision_id = "DECISION_001"

    graph.add_node(
        decision_id,
        node_type="DECISION",
        label=result["decision"],
        confidence=float(result["confidence"])
    )

    graph.add_edge(
        claim_id,
        decision_id,
        relationship="RESULTED_IN"
    )

    # Connect conflicts to decision
    for index in range(len(result["conflicts"])):

        graph.add_edge(
            f"CONFLICT_{index + 1}",
            decision_id,
            relationship="INFLUENCED_DECISION"
        )

    # Connect missing information to decision
    for index in range(len(result["missing_information"])):

        graph.add_edge(
            f"MISSING_{index + 1}",
            decision_id,
            relationship="INFLUENCED_DECISION"
        )

    # Connect policy to decision
    graph.add_edge(
        policy_id,
        decision_id,
        relationship="POLICY_CHECKED"
    )

    return graph


def save_evidence_graph(graph):

    nx.write_graphml(
        graph,
        "audit/evidence_graph.graphml"
    )

    print("\nEvidence graph saved successfully.")
