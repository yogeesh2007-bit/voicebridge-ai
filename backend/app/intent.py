import re
from .schemas import LanguageCode, IntentResponse

# Outcome-based patterns
OUTCOME_PATTERNS = [
    (r"apply.*internship|internship.*apply|resume.*email", "document_to_email"),
    (r"resume.*pdf|convert.*pdf|pdf.*resume", "document_to_email"),
    (r"email.*resume|send.*resume", "document_to_email"),
    (r"invoice|bill|billing|create.*bill", "create_invoice"),
]

COMPANY_KEYWORDS = ["zoho", "tcs", "infosys", "wipro", "hcl", "accenture", "google", "microsoft", "amazon"]
DOC_KEYWORDS = ["resume", "cv", "document", "file"]


def parse(transcript: str, language: LanguageCode) -> IntentResponse:
    t = transcript.lower()
    intent = "unknown"
    for pat, name in OUTCOME_PATTERNS:
        if re.search(pat, t):
            intent = name
            break
    # outcome-first phrasing
    if "help me" in t or "apply" in t:
        if "resume" in t or "internship" in t or "email" in t:
            intent = "document_to_email"

    entities = {}
    # company detection
    DISPLAY = {"zoho":"Zoho","tcs":"TCS","infosys":"Infosys","wipro":"Wipro",
               "hcl":"HCL","accenture":"Accenture","google":"Google",
               "microsoft":"Microsoft","amazon":"Amazon"}
    for c in COMPANY_KEYWORDS:
        if c in t:
            entities["company"] = DISPLAY.get(c, c.capitalize())
            break
    # language output detection
    if "english" in t or "अंग्रेज़ी" in transcript:
        entities["output_language"] = "en"
    # numbers for billing
    m = re.search(r"(\d+)\s*(kg|kgs|kilogram)", t)
    if m:
        entities["quantity"] = int(m.group(1))
        entities["unit"] = m.group(2)
    price_m = re.search(r"(?:rs|₹|rupees?)\s*(\d+)|(\d+)\s*(?:rs|rupees)", t)
    if price_m:
        g = price_m.group(1) or price_m.group(2)
        entities["unit_price"] = int(g)
    item_m = re.search(r"(rice|wheat|sugar|oil|milk|flour)", t)
    if item_m:
        entities["item"] = item_m.group(1)

    needs_clarification = False
    clarification_question = None
    if intent == "document_to_email":
        if "company" not in entities:
            needs_clarification = True
            clarification_question = "Which company should the email be addressed to?"
    elif intent == "create_invoice":
        if "item" not in entities or "quantity" not in entities or "unit_price" not in entities:
            needs_clarification = True
            clarification_question = "Please provide item, quantity and unit price."
    elif intent == "unknown":
        needs_clarification = True
        clarification_question = "I didn't understand. Could you rephrase your goal?"

    return IntentResponse(intent=intent, entities=entities,
                         needs_clarification=needs_clarification,
                         clarification_question=clarification_question)
