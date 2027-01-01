def format_exchange_status(status):
    """
    Convert an exchange status into readable text.

    Example:
        pending_approval -> Pending Approval
    """

    return status.replace("_", " ").title()