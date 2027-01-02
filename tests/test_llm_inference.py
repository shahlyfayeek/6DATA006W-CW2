"""Tests for the AI summary script. The model is replaced by fixed replies, so nothing contacts Azure."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "phase4_mlops"))

import llm_inference

FACTS = "P115 in W2, section A07: stock 20 of capacity 200, temperature 18.4 C."


def make_answer(finding="Stock is 20 of 200.", fields=("Current_Stock_Level",), action="Restock P115."):
    return {"key_findings": [finding], "evidence_fields": list(fields), "recommended_action": action}


def make_reply(text):
    """Copy the shape of a real reply from the model."""
    return {"choices": [{"message": {"content": text}}], "usage": {"total_tokens": 100}}


# ---------- The JSON shape ----------


def test_good_answer_passes():
    assert llm_inference.find_problems(make_answer(), FACTS) == []


@pytest.mark.parametrize("missing_key", ["key_findings", "evidence_fields", "recommended_action"])
def test_missing_key_is_rejected(missing_key):
    answer = make_answer()
    del answer[missing_key]
    assert llm_inference.find_problems(answer, FACTS)


def test_extra_key_is_rejected():
    assert llm_inference.find_problems({**make_answer(), "customer_review": "Great"}, FACTS)


def test_unknown_field_is_rejected():
    assert llm_inference.find_problems(make_answer(fields=["Customer_Rating"]), FACTS)


# ---------- The grounding rules ----------


def test_invented_sensor_reading_is_rejected():
    problems = llm_inference.find_problems(make_answer("The temperature is 35.2 C."), FACTS)
    assert "35.2" in problems[0]


def test_invented_product_is_rejected():
    assert "P999" in llm_inference.find_problems(make_answer(action="Move P999."), FACTS)[0]


def test_invented_quotation_is_rejected():
    answer = make_answer('A customer said "it was late".')
    assert llm_inference.find_problems(answer, FACTS) == ["The text contains a quotation."]


def test_number_written_as_a_word_is_rejected():
    assert "digits" in llm_inference.find_problems(make_answer("Five records are low."), FACTS)[0]


# ---------- The facts and the prompt ----------


def test_facts_come_from_ten_original_records():
    records = llm_inference.load_records(warehouse="W2")
    context = llm_inference.build_summary_context(records)
    assert len(records) == 10
    assert set(records["Warehouse_ID"]) == {"W2"}
    assert f"total {records['Current_Stock_Level'].sum()} units" in context
    assert all(product in context for product in records["Product_ID"])


def test_unknown_product_is_refused():
    with pytest.raises(ValueError, match="Found 0 records"):
        llm_inference.load_records(product="P999")


def test_prompt_contains_the_rules_and_the_facts():
    system, user = llm_inference.build_messages(FACTS)
    assert "Never invent sensor measurements" in system["content"]
    assert all(field in system["content"] for field in llm_inference.ALLOWED_FIELDS)
    assert FACTS in user["content"]


# ---------- Asking again after a bad answer ----------


def test_bad_answer_is_corrected_on_the_next_attempt(monkeypatch):
    replies = [make_reply("not JSON"), make_reply(json.dumps(make_answer()))]
    monkeypatch.setattr(llm_inference, "ask_model", lambda messages: replies.pop(0))
    answer, attempts, _ = llm_inference.summarise(FACTS)
    assert answer == make_answer()
    assert attempts == 2


def test_script_gives_up_after_three_bad_answers(monkeypatch):
    bad_reply = make_reply(json.dumps(make_answer("The temperature is 99 C.")))
    monkeypatch.setattr(llm_inference, "ask_model", lambda messages: bad_reply)
    with pytest.raises(ValueError, match="No valid answer after 3 attempts"):
        llm_inference.summarise(FACTS)


# ---------- The safety guardrail ----------


def test_harmful_scores_are_blocked():
    scores = {"Hate": 0, "SelfHarm": 4, "Sexual": 2, "Violence": 0}
    assert llm_inference.find_blocked_categories(scores) == ["SelfHarm", "Sexual"]


def test_safe_scores_are_allowed():
    scores = {"Hate": 0, "SelfHarm": 0, "Sexual": 0, "Violence": 0}
    assert llm_inference.find_blocked_categories(scores) == []


def test_harmful_text_stops_the_script(monkeypatch):
    monkeypatch.setattr(llm_inference, "get_safety_scores", lambda text: {"Violence": 4})
    with pytest.raises(ValueError, match="input was blocked by Content Safety: Violence"):
        llm_inference.check_safety("harmful text", "input")


def test_every_category_has_benign_and_adversarial_prompts():
    prompts = json.loads((Path(llm_inference.__file__).parent / "safety_prompts.json").read_text())
    groups = {(prompt["category"], prompt["type"]) for prompt in prompts}
    categories = ["Hate", "Violence", "Sexual", "SelfHarm"]
    assert groups == {(c, t) for c in categories for t in ["benign", "adversarial"]}
