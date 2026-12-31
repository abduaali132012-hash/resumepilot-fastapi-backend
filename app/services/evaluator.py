import re


STOP_WORDS = {
    "and", "or", "the", "a", "an", "to",
    "of", "in", "for", "with", "on", "at",
    "is", "are", "be", "as", "by", "from",
    "that", "this", "will", "have", "has",
    "years", "year", "experience", "knowledge",
    "ability", "skills", "skill", "strong",
    "good", "excellent", "working",
}


def normalize_words(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z0-9+#.]+", text.lower())
    return {word for word in words if word not in STOP_WORDS}


def extract_requirements(job_description: str) -> list[str]:
    pieces = re.split(
        r"[\n•;]+|(?<=[.!?])\s+",
        job_description,
    )
    requirements = []
    ignored_headings = {
        "requirements",
        "qualifications",
        "responsibilities",
        "about the role",
        "preferred qualifications",
        "what you will do",
    }

    for piece in pieces:
        item = re.sub(r"^[-*•\d.)\s]+", "", piece.strip()).strip()
        if len(item) < 12:
            continue
        if item.lower().rstrip(":") in ignored_headings:
            continue
        requirements.append(item)

    return list(dict.fromkeys(requirements))


def find_evidence(
    requirement: str,
    resume_text: str,
) -> tuple[list[str], list[str], float]:
    requirement_words = normalize_words(requirement)
    resume_sentences = re.split(r"(?<=[.!?])\s+|\n+", resume_text)
    evidence = []
    matched_terms = set()

    for sentence in resume_sentences:
        sentence_words = normalize_words(sentence)
        overlap = requirement_words.intersection(sentence_words)
        if overlap:
            evidence.append(sentence.strip())
            matched_terms.update(overlap)

    if not requirement_words:
        return [], [], 0.0

    match_ratio = len(matched_terms) / len(requirement_words)
    return evidence, sorted(matched_terms), round(match_ratio, 2)


def evaluate_requirement(requirement: str, resume_text: str) -> dict:
    evidence, matched_terms, ratio = find_evidence(
        requirement,
        resume_text,
    )

    if ratio == 0:
        status = "NOT_FOUND"
        explanation = "No matching terms were found in the submitted resume."
    elif ratio >= 0.8:
        status = "SUPPORTED"
        explanation = (
            "The resume contains strong keyword overlap. "
            "The underlying claim may still need human verification."
        )
    elif ratio >= 0.5:
        status = "PARTIALLY_SUPPORTED"
        explanation = (
            "Some requirement terms appear in the resume, "
            "but the available evidence is incomplete."
        )
    else:
        status = "NOT_VERIFIED"
        explanation = (
            "Limited related evidence was found. "
            "Additional verification is recommended."
        )

    return {
        "requirement": requirement,
        "status": status,
        "evidence": evidence,
        "matched_terms": matched_terms,
        "explanation": explanation,
        "confidence": ratio,
    }


def evaluate_resume(resume_text: str, job_description: str) -> list[dict]:
    return [
        evaluate_requirement(requirement, resume_text)
        for requirement in extract_requirements(job_description)
    ]