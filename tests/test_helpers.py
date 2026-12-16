import pytest

from symspellpy.helpers import (
    case_transfer_matching,
    case_transfer_similar,
    is_acronym,
    parse_words,
    to_similarity,
)


@pytest.fixture
def get_acronyms() -> list[tuple[str, dict[str, bool]]]:
    return [
        ("ABCDE", {"default": True, "digits": True}),
        ("AB12E", {"default": True, "digits": True}),
        ("abcde", {"default": False, "digits": False}),
        ("ABCde", {"default": False, "digits": False}),
        ("abcDE", {"default": False, "digits": False}),
        ("abCDe", {"default": False, "digits": False}),
        ("abc12", {"default": False, "digits": True}),
        ("ab12e", {"default": False, "digits": True}),
    ]


@pytest.fixture
def get_similar_texts() -> list[tuple[str, str, str]]:
    return [
        (
            "Haaw is the weeather in New York?",
            "how is the weather in new york?",
            "How is the weather in New York?",
        ),
        ("Wethr in New Yoork", "weather in new york", "Weather in New York"),
        ("Efthr in New Yoork", "weather in new york", "WEather in New York"),
        ("efthr in New Yoork", "weather in new york", "weather in New York"),
        ("eTr in New Yoork", "weather in new york", "weaTHEr in New York"),
        ("hoW eqr", "Haaaw er", "haaaW er"),
        ("hOW eqr", "Haaaw er", "hAAAW er"),
    ]


class TestHelpers:
    def test_to_similarity(self):
        length = 20

        assert pytest.approx(0.7) == to_similarity(6, length)  # pyright: ignore[reportUnknownMemberType]
        assert -1 == to_similarity(-1, length)

    def test_is_acronym(self, get_acronyms: list[tuple[str, dict[str, bool]]]):
        for word, expected in get_acronyms:
            assert expected["default"] == is_acronym(word)
            assert expected["digits"] == is_acronym(word, True)

    def test_case_transfer_matching_diff_lengths(self):
        with pytest.raises(ValueError) as excinfo:
            case_transfer_matching("abc", "abcd")
        assert (
            "'cased_text' and 'uncased_text' don't have the same length, use "
            "case_transfer_similar() instead"
        ) == str(excinfo.value)

    def test_case_transfer_matching(self):
        cased_text = "Haw is the eeather in New York?"
        uncased_text = "how is the weather in new york?"

        # the uncased_text text with the casing transferred from
        # the cased_text text
        assert "How is the weather in New York?" == case_transfer_matching(
            cased_text, uncased_text
        )

    def test_case_transfer_similar_empty_wo_casing(self):
        cased_text = "Haw is the eeather in New York?"
        uncased_text = ""

        assert uncased_text == case_transfer_similar(cased_text, uncased_text)

    def test_case_transfer_similar_empty_w_casing(self):
        with pytest.raises(ValueError) as excinfo:
            case_transfer_similar("", "abcd")
        assert "'cased_text' cannot be empty" == str(excinfo.value)

    def test_case_transfer_similar(self, get_similar_texts: list[tuple[str, str, str]]):
        for cased_text, uncased_text, expected in get_similar_texts:
            assert expected == case_transfer_similar(cased_text, uncased_text)

    @pytest.mark.parametrize(
        "phrase, preserve_case, expected",
        [
            # Arabic harakat and shadda are combining marks, not word separators
            (
                "ذَهَبَ مُحَمَّدٌ إِلَى الْمَدْرَسَةِ",
                False,
                ["ذَهَبَ", "مُحَمَّدٌ", "إِلَى", "الْمَدْرَسَةِ"],
            ),
            ("هذا مهم جداً.", False, ["هذا", "مهم", "جداً"]),
            # Devanagari vowel signs and virama
            ("हिन्दी भाषा", False, ["हिन्दी", "भाषा"]),
            # decomposed accents
            ("Cafe\u0301 au lait", True, ["Cafe\u0301", "au", "lait"]),
            ("cafe\u0301's menu", False, ["cafe\u0301's", "menu"]),
        ],
    )
    def test_parse_words_keeps_combining_marks(self, phrase, preserve_case, expected):
        assert expected == parse_words(phrase, preserve_case=preserve_case)
