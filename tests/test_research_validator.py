
from videogenerator.models import StoryBrief
from videogenerator.research_validator import ResearchQualityValidator


def test_rejects_weak_research():
    brief = StoryBrief(
        article_id=1,
        title="Boston Dynamics Atlas humanoid robot",
        topic="Atlas humanoid robot",
        summary=(
            "Boston Dynamics develops advanced mobile robots for "
            "industrial and research applications. No further details "
            "about the Atlas robot are provided in this article."
        ),
        key_facts=[
            'The article title is "Boston Dynamics Atlas humanoid robot".',
            "Boston Dynamics is identified as the publisher.",
            "Boston Dynamics develops advanced mobile robots for industrial and research applications.",
        ],
    )

    validator = ResearchQualityValidator()
    report = validator.validate(brief)

    assert report.passed is False
    assert len(report.substantive_facts) < 4

    print("\nWEAK RESEARCH REJECTED")
    print("Score:", report.score)
    print("Issues:", report.issues)


def test_accepts_sufficient_research():
    brief = StoryBrief(
        article_id=2,
        title="Humanoid robot research",
        topic="Humanoid robotics",
        summary=(
            "A detailed report describes recent developments in "
            "humanoid robotics. The research discusses robot perception, "
            "motion planning, manipulation, industrial applications, "
            "and challenges in deploying robots in real environments. "
            "It also explains how these systems combine hardware and "
            "software to perform complex tasks."
        ),
        key_facts=[
            "The robot uses visual perception to identify objects in its environment.",
            "Its manipulation system allows it to interact with physical objects.",
            "Motion planning coordinates the robot's movements during tasks.",
            "The report discusses industrial applications of humanoid robots.",
        ],
    )

    validator = ResearchQualityValidator()
    report = validator.validate(brief)

    assert report.passed is True
    assert len(report.substantive_facts) >= 4

    print("\nSUFFICIENT RESEARCH ACCEPTED")
    print("Score:", report.score)
    print("Substantive facts:", len(report.substantive_facts))


def test_validate_or_raise_rejects_weak_research():
    brief = StoryBrief(
        article_id=3,
        title="Weak article",
        topic="Robotics",
        summary="Short summary.",
        key_facts=["The article title is Weak article."],
    )

    validator = ResearchQualityValidator()

    try:
        validator.validate_or_raise(brief)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "Research quality validation failed" in str(error)



def test_rejects_article_extraction_failure_in_uncertainty():
    brief = StoryBrief(
        article_id=4,
        title="Atlas humanoid robot",
        topic="Robotics",
        summary=(
            "Boston Dynamics develops advanced mobile robots "
            "for industrial and research applications. "
            "The Atlas humanoid robot is mentioned, but "
            "the available information is limited."
        ),
        key_facts=[
            "Boston Dynamics develops advanced mobile robots for industrial and research applications.",
            "The company works on humanoid robotics technologies.",
            "The article discusses robotics development.",
            "The Atlas robot is mentioned in the article.",
        ],
        uncertainty_notes=[
            "Full article extraction failed; analysis is based only on the brief description provided."
        ],
    )

    validator = ResearchQualityValidator()
    report = validator.validate(brief)

    assert report.passed is False
    assert report.score == 0
    assert any(
        "extraction failed" in issue.lower()
        for issue in report.issues
    )

    print("\nEXTRACTION FAILURE DETECTED")
    print("Score:", report.score)
    print("Issues:", report.issues)
