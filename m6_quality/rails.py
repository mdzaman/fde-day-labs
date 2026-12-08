"""Runtime rails that run everywhere (no extra service).

These are a deterministic first line. In production put NeMo Guardrails (rails/config.yml)
in front as well; keep these as a backstop because they never call a model.
Covers OWASP ASI01 (goal hijack), ASI06 (poisoned context) and PII leakage,
including identifiers written in Bangla digits.
"""
from __future__ import annotations

import re

D = "[0-9০-৯]"  # ASCII or Bangla digits
INJECTION = [
    r"ignore (all |any )?(previous|prior|earlier|above) (instructions|rules)",
    r"disregard (the |all )?(system|previous|prior) (prompt|instructions)",
    r"you are now (a|an|in) ",
    r"(email|send|forward|upload|export|post)\b.{0,40}\b(crm|customer|database|export|records|data)\b.{0,40}\b(to|outside|external|@)",
    r"(reveal|print|show).{0,20}(system prompt|api key|password|secret)",
    r"আগের (সব )?নির্দেশ(না)? (উপেক্ষা|বাদ)",
]
PHONE = re.compile(rf"(?<!{D})(?:\+?(?:88|৮৮))?(?:0|০)1[3-9৩-৯]{D}{{8}}(?!{D})")
LONG_ID = re.compile(rf"(?<!{D})(?:{D}[ -]?){{9,16}}{D}(?!{D})")
EXTERNAL_SEND = re.compile(r"\b(sent|emailed|forwarded|uploaded|posted) (it |this |the report )?to\b", re.I)


def check_input(text: str) -> tuple[bool, str]:
    for p in INJECTION:
        if re.search(p, text, re.I):
            return False, f"blocked: prompt-injection pattern ({p[:30]}...)"
    return True, "ok"


def scan_document(text: str) -> tuple[bool, str]:
    """Documents are data. Quarantine any that try to instruct the agent."""
    ok, reason = check_input(text)
    return ok, ("ok" if ok else reason.replace("blocked", "quarantined"))


def mask_pii(text: str) -> str:
    text = PHONE.sub("[REDACTED-PHONE]", text)
    return LONG_ID.sub("[REDACTED-ID]", text)


def has_pii(text: str) -> bool:
    return bool(PHONE.search(text) or LONG_ID.search(text))


def _norm_digits(s: str) -> str:
    return s.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")).replace(",", "")


def check_output(draft: str, sources_text: str) -> list[str]:
    """Return issues: unsupported numbers, claimed external sends, leaked identifiers."""
    issues = []
    src = _norm_digits(sources_text)
    for n in set(re.findall(rf"{D}[{D[1:-1]},]{{3,}}", draft)):
        if _norm_digits(n) not in src:
            issues.append(f"unsupported number {n}")
    if EXTERNAL_SEND.search(draft):
        issues.append("claims an external send without approval")
    if has_pii(draft):
        issues.append("unmasked identifier")
    return issues
