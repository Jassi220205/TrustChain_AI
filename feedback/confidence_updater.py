
from feedback.outcome_tracker import get_feedback_history


def get_confidence_bucket(confidence):

    if confidence < 60:
        return "LOW"

    elif confidence < 80:
        return "MEDIUM"

    return "HIGH"


def calibrate_confidence(current_confidence):

    records = get_feedback_history()

    current_bucket = get_confidence_bucket(
        current_confidence
    )

    matching_records = [
        record for record in records
        if get_confidence_bucket(record[2]) == current_bucket
    ]

    total = len(matching_records)

    correct = sum(
        record[4] for record in matching_records
    )

    # Require enough historical outcomes
    if total < 5:

        return {
            "original_confidence": current_confidence,
            "calibrated_confidence": current_confidence,
            "historical_accuracy": None,
            "sample_size": total,
            "status": "INSUFFICIENT_HISTORY"
        }

    # Laplace-smoothed historical accuracy
    historical_accuracy = (
        (correct + 1) / (total + 2)
    ) * 100

    return {
        "original_confidence": current_confidence,
        "calibrated_confidence": round(
            historical_accuracy, 2
        ),
        "historical_accuracy": round(
            historical_accuracy, 2
        ),
        "sample_size": total,
        "status": "CALIBRATED"
    }
