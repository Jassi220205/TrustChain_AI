
def validate_policy(claim, policy):
    violations = []
    missing_information = []

    if claim["amount"] > policy["maximum_amount"]:
        violations.append({
            "rule": "MAXIMUM_AMOUNT",
            "description": "Claim exceeds the maximum reimbursement limit."
        })

    if not claim["manager_approved"]:
        missing_information.append({
            "field": "manager_approval",
            "description": "Manager approval is missing."
        })

    return violations, missing_information
