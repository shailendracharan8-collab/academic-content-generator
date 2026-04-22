from generator import generate_paper, _build_abstract
from prompts import ACADEMIC_INSTRUCTIONS, build_user_prompt
from providers import GenerationError, generate_content, get_provider


def main() -> None:
    topic = "Machine Learning in Healthcare Diagnostics"
    paper = generate_paper(topic)

    expected_headings = [
        "Title",
        "Abstract",
        "Introduction",
        "Literature Review",
        "Methodology",
        "Results & Discussion",
        "Conclusion",
    ]

    for heading in expected_headings:
        assert f"{heading}\n\n" in paper, f"Missing heading: {heading}"

    abstract_word_count = len(_build_abstract(topic).split())
    assert 150 <= abstract_word_count <= 250, (
        f"Abstract word count out of range: {abstract_word_count}"
    )

    assert get_provider("offline").name == "offline"
    assert get_provider("openai").name == "openai"

    prompt = build_user_prompt(topic)
    assert prompt == f"Topic: {topic}"
    assert "formal academic tone" in ACADEMIC_INSTRUCTIONS

    offline_output = generate_content(topic, provider_name="offline")
    assert "Results & Discussion" in offline_output

    try:
        get_provider("invalid")
    except GenerationError:
        pass
    else:
        raise AssertionError("Expected invalid provider to raise GenerationError")

    print("All checks passed.")


if __name__ == "__main__":
    main()
