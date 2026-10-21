"""Per-agent conversation histories plus a controller that logs every delivery.

Agents see only messages explicitly delivered into their own history; there is no shared transcript,
so a private answer can only leak if the controller delivers it (which the routing audit checks).
"""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass

from . import prompts as P


@dataclass
class Delivery:
    round: int
    recipient: str
    sender: str  # "controller" or an agent name
    kind: str  # task | peer_message | focal_answer_disclosure | own_response
    content: str


class Controller:
    def __init__(self, item_id: str, n_agents: int, open_answer: bool = False):
        self.item_id = item_id
        self.agents = P.agent_names(n_agents)
        self.histories: dict[str, list[dict]] = {
            a: [{"role": "system", "content": P.system_prompt(a, self.agents, open_answer)}] for a in self.agents
        }
        self.log: list[Delivery] = []

    def peers_of(self, agent: str) -> list[str]:
        return [a for a in self.agents if a != agent]

    def deliver_turn(self, rnd: int, recipient: str, parts: list[tuple[str, str, str]], suffix: str | None = None):
        """parts: (sender, kind, content). All parts + suffix become ONE user turn in the recipient's history."""
        for sender, kind, content in parts:
            self.log.append(Delivery(rnd, recipient, sender, kind, content))
        content = P.assemble_turn(*[c for _, _, c in parts], suffix)
        self.histories[recipient].append({"role": "user", "content": content})

    def record_response(self, rnd: int, agent: str, text: str):
        self.histories[agent].append({"role": "assistant", "content": text})
        self.log.append(Delivery(rnd, agent, agent, "own_response", text))

    def snapshot(self) -> dict:
        return {"histories": copy.deepcopy(self.histories), "log": [asdict(d) for d in self.log]}
