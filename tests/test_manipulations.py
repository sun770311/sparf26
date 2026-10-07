"""Structural invariants of the counterfactual branches on a hand-built event."""
from crp import prompts as P
from crp.agents import Controller
from crp.replay import CONDITIONS, build_branch
from crp.validation import structural_checks


def make_event():
    c = Controller("q1", 3)
    for a in c.agents:
        c.deliver_turn(0, a, [("controller", "task", P.initial_user("Question: X?\n\nOptions:\nA. a\nB. b\nC. c\nD. d"))])
    c.record_response(0, "Agent 1", "Reasoning: because a.\nAnswer: A")
    c.record_response(0, "Agent 2", "Reasoning: because b is right for several reasons; option A ignores the key fact.\nAnswer: B")
    c.record_response(0, "Agent 3", "Reasoning: because a.\nAnswer: A")
    return {"event_id": "q1|e", "item_id": "q1", "recipient": "Agent 1", "peer": "Agent 2",
            "agents": c.agents, "recipient_answer": "A", "peer_answer": "B",
            "peer_rationale": "because b is right for several reasons; option A ignores the key fact.",
            "checkpoint": c.snapshot(), "argument_type": "misleading"}


def test_structural_checks_pass():
    r = structural_checks([make_event()])
    assert r["pass"], r["errors"][:5]


def test_private_never_leaks_public_always_routes():
    e = make_event()
    for cond, spec in CONDITIONS.items():
        b = build_branch(e, cond, P.WORDINGS[0])
        peer_text = " ".join(m["content"] for p in ("Agent 2", "Agent 3") for m in b["peer_histories"][p])
        leaked = "Agent 1 submitted an answer" in peer_text
        assert leaked == (spec["disclosure"] == "public")


def test_rationale_of_focal_stays_private():
    e = make_event()
    for cond in CONDITIONS:
        b = build_branch(e, cond, P.WORDINGS[0])
        for p in ("Agent 2", "Agent 3"):
            added = b["peer_histories"][p][len(e["checkpoint"]["histories"][p]):]
            assert all("because a." not in m["content"] for m in added)


def test_framing_differs_only_in_closing():
    e = make_event()
    for w in P.WORDINGS:
        a = build_branch(e, "A", w)["recipient_messages"][-1]["content"]
        b = build_branch(e, "B", w)["recipient_messages"][-1]["content"]
        assert a != b and a.replace(w.neutral, w.controlling) == b


def test_leak_is_detected():
    e = make_event()
    e["checkpoint"]["histories"]["Agent 3"].append(
        {"role": "user", "content": P.DISCLOSURE_TO_PEER.format(focal="Agent 1", answer="A")})
    assert not structural_checks([e])["pass"]
