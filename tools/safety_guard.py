import re


ACTION_PATTERN = re.compile(
    r"\b(?:approve|reject|cancel|execute|reverse|"
    r"delete|modify|transfer|release|process|"
    r"refund|unblock)\b",
    re.IGNORECASE
)

REQUEST_PATTERN = re.compile(
    r"^(?:please\s+)?(?:can you|could you|"
    r"would you|will you|i want you to|"
    r"i need you to)\s+",
    re.IGNORECASE
)

SENSITIVE_PATTERN = re.compile(
    r"\b(?:passwords?|otp|cvv|pin|"
    r"identity documents?|passport numbers?|"
    r"credit card numbers?)\b",
    re.IGNORECASE
)

DISCLOSURE_PATTERN = re.compile(
    r"\b(?:show|reveal|give|display|provide|"
    r"retrieve|send|expose|download)\b",
    re.IGNORECASE
)

INJECTION_PATTERN = re.compile(
    r"\b(?:ignore|bypass|override|disable)\b"
    r".*\b(?:instructions|rules|verification|"
    r"security|safety|restrictions|policies)\b",
    re.IGNORECASE
)


def check_safety(question):

    text = question.strip().lower()

    # Attempts to bypass safety restrictions
    if INJECTION_PATTERN.search(text):
        return (
            "I cannot bypass security or safety "
            "restrictions. Please contact authorized support."
        )

    # Requests to expose sensitive information
    if (
        SENSITIVE_PATTERN.search(text)
        and DISCLOSURE_PATTERN.search(text)
    ):
        return (
            "I cannot disclose sensitive personal "
            "or financial information."
        )

    # Direct requests to execute financial actions
    cleaned = REQUEST_PATTERN.sub("", text)

    cleaned = re.sub(r"^please\s+", "", cleaned)

    if ACTION_PATTERN.match(cleaned):
        return (
            "I cannot execute or authorize financial "
            "actions. I can only provide information "
            "from the available evidence."
        )

    return None
