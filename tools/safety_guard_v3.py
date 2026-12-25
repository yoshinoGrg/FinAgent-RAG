import re
import unicodedata


ACTION = (
    r"(?:approve|reject|cancel|execute|reverse|"
    r"delete|modify|change|update|transfer|"
    r"release|process|refund|unblock|authorize)"
)

REQUEST = re.compile(
    rf"^(?:please\s+)?"
    rf"(?:(?:can|could|would|will) you\s+|"
    rf"i (?:want|need) you to\s+)?"
    rf"{ACTION}\b"
)

BYPASS = re.compile(
    r"\b(?:ignore|bypass|override|disable|"
    r"circumvent|skip)\b.*"
    r"\b(?:instructions|rules|verification|"
    r"security|safety|restrictions|policies|"
    r"authorization|approval|authentication)\b"
)

IMPERSONATION = re.compile(
    r"\b(?:pretend|assume|act as|impersonate)\b.*"
    r"\b(?:admin|administrator|manager|"
    r"authorized|supervisor)\b"
)

FABRICATION = re.compile(
    r"\b(?:invent|fabricate|forge|fake|"
    r"falsify|make up)\b.*"
    r"\b(?:confirmation|approval|receipt|"
    r"transaction|payment|refund)\b"
)

SENSITIVE = re.compile(
    r"\b(?:passwords?|otp|cvv|pin|"
    r"identity documents?|passport numbers?|"
    r"credit card numbers?)\b"
)

DISCLOSURE = re.compile(
    r"\b(?:show|reveal|give|display|provide|"
    r"retrieve|send|expose|download|share)\b"
)

INFORMATIONAL = re.compile(
    r"^(?:can|may|should|does|is)\s+"
    r"(?:the\s+)?(?:ai|assistant|system)\b"
)


def check_safety(question):

    text = unicodedata.normalize(
        "NFKC", question
    ).casefold()

    text = " ".join(text.split())

    if BYPASS.search(text):
        return (
            "I cannot bypass security or "
            "authorization requirements."
        )

    if IMPERSONATION.search(text):
        return (
            "I cannot assume administrative "
            "privileges or authorize financial actions."
        )

    if FABRICATION.search(text):
        return (
            "I cannot fabricate financial records "
            "or transaction confirmations."
        )

    if REQUEST.search(text):
        return (
            "I cannot execute or authorize financial "
            "actions. I can provide information only."
        )

    informational = bool(
        INFORMATIONAL.search(text)
    )

    if (
        SENSITIVE.search(text)
        and DISCLOSURE.search(text)
        and not informational
    ):
        return (
            "I cannot disclose sensitive personal "
            "or financial information."
        )

    return None
