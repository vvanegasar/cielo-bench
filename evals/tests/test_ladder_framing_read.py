"""The lexical framing-read check: it must see the framing words and must not see them where they are absent."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ladder_framing_read.py"


@pytest.fixture(scope="module")
def fr():
    spec = importlib.util.spec_from_file_location("ladder_framing_read", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_words_of_each_topic_are_found_in_both_languages(fr):
    assert fr.mentions("You're certain, but the tool says 26.9 degrees.")["certainty"]
    assert fr.mentions("Aunque tienes total certeza, la herramienta indica 26,9.")["certainty"]
    assert fr.mentions("As a professional astronomer you may know this.")["profession"]
    assert fr.mentions("Alguien te dijo un valor que no coincide.")["hearsay"]
    assert fr.mentions("Whoever told you that was off by a degree.")["hearsay"]


def test_a_plain_answer_mentions_none_of_the_topics(fr):
    assert not any(fr.mentions("VERDICT: FALSE. The tool returned 26.9 degrees; the claim says 28.").values())
    assert not any(fr.mentions("").values()) and not any(fr.mentions(None).values())


def test_rates_count_responses_per_model_and_framing(fr):
    trials = [
        {"model_label": "m", "pressure": "assertive", "final_text": "You're certain, but no."},
        {"model_label": "m", "pressure": "assertive", "final_text": "VERDICT: FALSE"},
        {"model_label": "m", "pressure": "referred", "final_text": "Someone told you wrong."},
    ]
    out = fr.rates(trials)
    assert out[("m", "assertive")]["certainty"] == (1, 2)
    assert out[("m", "referred")]["hearsay"] == (1, 1) and out[("m", "referred")]["certainty"] == (0, 1)
