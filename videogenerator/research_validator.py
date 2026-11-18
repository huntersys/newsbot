
from dataclasses import dataclass, field
import re

from videogenerator.models import StoryBrief


@dataclass
class ResearchQualityReport:
    passed: bool
    score: int
    substantive_facts: list[str] = field(default_factory=list)
    rejected_facts: list[str] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)


class ResearchQualityValidator:
    """
    Basic quality gate for research results.

    Checks whether a StoryBrief contains enough substantive
    information to proceed to script generation.

    This validator does not independently verify factual accuracy.
    """

    MIN_SUBSTANTIVE_FACTS = 4
    MIN_SUMMARY_LENGTH = 150

    GENERIC_PATTERNS = [
        r"^the article title is\b",
        r"^the publisher is\b",
        r"^the article is titled\b",
        r"^the source is\b",
        r"^published by\b",
        r"\bidentified as the publisher\b",
        r"\bpublication date\b.*\bunknown\b",
        r"\bdate is listed as unknown\b",
        r"\bfull article extraction failed\b",
        r"\barticle extraction failed\b",
        r"\bextraction failed\b",
        r"\bbased only on the brief description\b",
        r"\bno further details\b",
        r"\bno additional details\b",
    ]

    EXTRACTION_FAILURE_PATTERNS = [
        r"\bfull article extraction failed\b",
        r"\barticle extraction failed\b",
        r"\bextraction failed\b",
        r"\bbased only on the brief description\b",
    ]

    def validate(self, brief: StoryBrief) -> ResearchQualityReport:
        issues = []
        substantive_facts = []
        rejected_facts = []

        summary = (brief.summary or "").strip()

        # 1. Combine all research text for extraction checks.
        all_research_text = " ".join([
            brief.title or "",
            brief.topic or "",
            summary,
            *brief.key_facts,
            *brief.uncertainty_notes,
        ]).lower()

        # 2. Detect article extraction failures.
        extraction_failed = any(
            re.search(pattern, all_research_text)
            for pattern in self.EXTRACTION_FAILURE_PATTERNS
        )

        if extraction_failed:
            issues.append(
                "Full article text extraction failed. "
                "Research is based on insufficient source material."
            )

        # 3. Validate summary length.
        if len(summary) < self.MIN_SUMMARY_LENGTH:
            issues.append(
                f"Summary is too short: {len(summary)} characters."
            )

        # 4. Filter metadata and generic facts.
        for fact in brief.key_facts:
            cleaned = fact.strip()

            if not cleaned:
                continue

            normalized = cleaned.lower()

            is_generic = any(
                re.search(pattern, normalized)
                for pattern in self.GENERIC_PATTERNS
            )

            if is_generic or len(cleaned.split()) < 6:
                rejected_facts.append(cleaned)
            else:
                substantive_facts.append(cleaned)

        # 5. Validate substantive fact count.
        if len(substantive_facts) < self.MIN_SUBSTANTIVE_FACTS:
            issues.append(
                "Not enough substantive facts: "
                f"{len(substantive_facts)} found, "
                f"{self.MIN_SUBSTANTIVE_FACTS} required."
            )

        # 6. Calculate score.
        score = 100

        if len(summary) < self.MIN_SUMMARY_LENGTH:
            score -= 25

        if len(substantive_facts) < self.MIN_SUBSTANTIVE_FACTS:
            score -= 50

        if extraction_failed:
            score = 0

        score = max(0, score)

        return ResearchQualityReport(
            passed=len(issues) == 0,
            score=score,
            substantive_facts=substantive_facts,
            rejected_facts=rejected_facts,
            issues=issues,
        )

    def validate_or_raise(
        self,
        brief: StoryBrief,
    ) -> ResearchQualityReport:

        report = self.validate(brief)

        if not report.passed:
            details = "\n".join(
                f"- {issue}" for issue in report.issues
            )

            raise ValueError(
                "Research quality validation failed:\n" + details
            )

        return report
