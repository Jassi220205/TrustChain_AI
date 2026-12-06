
def attribute_error(predicted, actual):

    if predicted == actual:
        return "NO_ERROR"

    if predicted == "APPROVE" and actual == "REJECT":
        return "FALSE_APPROVAL"

    if predicted == "REJECT" and actual == "APPROVE":
        return "FALSE_REJECTION"

    if predicted == "REVIEW" and actual == "APPROVE":
        return "UNNECESSARY_REVIEW"

    if predicted == "REVIEW" and actual == "REJECT":
        return "REVIEW_RESOLVED_AS_REJECTION"

    if predicted == "APPROVE" and actual == "REVIEW":
        return "MISSED_REVIEW"

    if predicted == "REJECT" and actual == "REVIEW":
        return "PREMATURE_REJECTION"

    return "UNCLASSIFIED_MISMATCH"
