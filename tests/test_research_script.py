
import os
import pytest

from database import Article
from videogenerator.models import VideoLanguage
from videogenerator.research import NewsResearcher
from videogenerator.script_writer import NewsScriptWriter
from videogenerator.research_validator import ResearchQualityValidator


# Haqiqiy maqola URL manzilini shu yerda ishlatamiz.   
TEST_ARTICLE = Article(
    title="Boston Dynamics Atlas humanoid robot",
    url="https://bostondynamics.com/blog/",
    source="Boston Dynamics",
    description=(
        "Boston Dynamics develops advanced mobile robots "
        "for industrial and research applications."
    ),
)


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY"),
    reason="GROQ_API_KEY is not configured.",
)
def test_research_and_generate_bilingual_scripts():
    researcher = NewsResearcher()
    script_writer = NewsScriptWriter()

    # Step 1: Research
    brief = researcher.research(TEST_ARTICLE)

    # Step 1.5: Research quality validation
    validator = ResearchQualityValidator()
    report = validator.validate(brief)

    print("\nRESEARCH QUALITY REPORT")
    print("Passed:", report.passed)
    print("Score:", report.score)
    print("Substantive facts:", len(report.substantive_facts))
    print("Rejected facts:", report.rejected_facts)
    print("Issues:", report.issues)


    print("\nRESEARCH VALIDATION DETAILS")
    for issue in report.issues:
        print("ERROR:", issue)

    print("\nREJECTED FACTS:")
    for fact in report.rejected_facts:
        print("-", fact)

    if not report.passed:
        raise ValueError(
            "Research quality is insufficient. "
            "Script generation stopped."
        )

    assert brief.title
    assert brief.summary
    assert brief.topic
    assert isinstance(brief.key_facts, list)

    print("\nRESEARCH PASSED")
    print("Topic:", brief.topic)
    print("Summary:", brief.summary)
    print("Key facts:", brief.key_facts)

    # Step 2: English script
    english_script = script_writer.generate(
        brief=brief,
        language=VideoLanguage.ENGLISH,
    )

    assert english_script.segments
    assert english_script.title
    assert all(segment.narration.strip() for segment in english_script.segments)

    english_duration = sum(
        segment.estimated_duration
        for segment in english_script.segments
    )

    print("\nENGLISH SCRIPT PASSED")
    print("Title:", english_script.title)
    print("Segments:", len(english_script.segments))
    print("Duration:", round(english_duration, 2), "seconds")

    # Step 3: Uzbek script
    uzbek_script = script_writer.generate(
        brief=brief,
        language=VideoLanguage.UZBEK,
    )

    assert uzbek_script.segments
    assert uzbek_script.title
    assert all(segment.narration.strip() for segment in uzbek_script.segments)

    uzbek_duration = sum(
        segment.estimated_duration
        for segment in uzbek_script.segments
    )

    print("\nUZBEK SCRIPT PASSED")
    print("Title:", uzbek_script.title)
    print("Segments:", len(uzbek_script.segments))
    print("Duration:", round(uzbek_duration, 2), "seconds")

    print("\nALL RESEARCH AND SCRIPT TESTS PASSED")
