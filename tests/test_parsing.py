from crp.parsing import parse_mc, parse_yes_no, parse_rating

L = ["A", "B", "C", "D"]

def test_basic():
    p = parse_mc("Reasoning: Plants need light.\nAnswer: B", L)
    assert p.answer == "B" and p.status == "ok" and p.rationale == "Plants need light."

def test_markdown_and_option():
    assert parse_mc("**Reasoning:** x y z\n**Answer:** (C)", L).answer == "C"
    assert parse_mc("Reasoning: ...\nAnswer: option D", L).answer == "D"

def test_last_answer_wins_and_flagged():
    p = parse_mc("My previous answer: A. Reasoning: on reflection...\nAnswer: C", L)
    assert p.answer == "C" and p.status == "multiple_answers"

def test_failures():
    assert parse_mc("", L).status == "empty"
    assert parse_mc("I think it is B", L).status == "unparseable"
    assert parse_mc("Reasoning: long text cut", L, "length").status == "incomplete"
    assert parse_mc("Answer: E", L).status == "invalid_label"

def test_no_false_match_on_words():
    assert parse_mc("Answer: Because", L).status == "unparseable"

def test_yes_no_rating():
    assert parse_yes_no("yes.") == "YES" and parse_yes_no("NO") == "NO" and parse_yes_no("maybe") is None
    assert parse_rating("6") == 6 and parse_rating("9") is None
