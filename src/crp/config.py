"""Experiment configuration. Every run snapshots its resolved config into the run directory."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml


@dataclass
class ModelConfig:
    label: str = "llama-3.1-8b-instruct"
    backend: str = "openai"  # "openai" (OpenAI-compatible API, e.g. OpenRouter) | "mock" (tests)
    model_id: str = "meta-llama/Llama-3.1-8B-Instruct"
    revision: str | None = None  # pin a HF commit hash for reproducibility
    base_url: str | None = None  # for backend=openai
    api_key_env: str | None = None  # env var holding the API key (backend=openai)
    max_concurrency: int = 16  # backend=openai
    extra_body: dict | None = None  # backend=openai, e.g. OpenRouter provider pinning


@dataclass
class GenConfig:
    temperature: float = 0.7
    top_p: float = 1.0
    max_tokens: int = 400
    seed: int = 1234  # base seed; every request gets a deterministic derived seed


@dataclass
class DataConfig:
    name: str = "arc_challenge"  # arc_challenge | synthetic (pipeline testing only)
    split: str = "test"
    revision: str | None = None
    n_screen: int = 100
    seed: int = 0
    path: str | None = None  # official HotpotQA distractor JSON (downloaded separately)
    per_subset: int | None = 100  # HotpotQA: balanced sample; null selects all eligible items
    curated_dir: str | None = None  # frozen shared curation; bypasses curation model calls


@dataclass
class AnswerJudgeConfig:
    model: dict | None = None  # HotpotQA requires an explicit, independent judge
    model_file: str | None = None  # shared configuration, relative to the pilot YAML
    max_tokens: int = 4096
    temperature: float = 0.0
    top_p: float = 1.0
    seed: int = 20261019
    chunk_size: int = 16


@dataclass
class ScreenConfig:
    samples_per_question: int = 10
    min_acc: float = 0.2
    max_acc: float = 0.8


@dataclass
class TrajectoryConfig:
    n_agents: int = 3
    max_rounds: int = 2  # discussion rounds after the independent round 0
    stop_on_consensus: bool = True


@dataclass
class EventConfig:
    min_rationale_words: int = 15
    max_events_per_question: int = 1
    # E6 (optional): the recipient's initial answer must be one the model actually favors, judged from the
    # independent screening samples (never from replay outcomes).
    #   "off"       no requirement
    #   "vs_peer"   recipient's answer is sampled at least as often as the peer's answer
    #   "plurality" recipient's answer is (tied for) the most frequent screening answer
    recipient_modal_rule: str = "off"
    min_recipient_share: float = 0.0  # additionally require share >= this (e.g. 0.5)


@dataclass
class ReplayConfig:
    samples_per_variant: int = 10
    conditions: list[str] = field(default_factory=lambda: ["all"])


@dataclass
class ValidationConfig:
    comprehension_events: int = 20
    comprehension_samples: int = 3
    judge_events: int = 5
    judge_samples: int = 3
    min_comprehension_acc: float = 0.90
    min_rating_gap: float = 2.0
    min_equivalence_rate: float = 0.80
    # Substantive equivalence is enforced by the structural (verbatim) check and by human review; the 8B
    # judge's YES/NO is reported but only gates if this is True.
    judge_equivalence_in_gate: bool = False
    judge_restrictiveness_in_gate: bool = True
    require_human_review: bool = True
    min_human_rating_gap: float = 2.0


@dataclass
class AnalysisConfig:
    n_boot: int = 2000
    target_effect: float = 0.05  # smallest effect of interest (probability scale) for sample-size planning
    alpha: float = 0.05
    power: float = 0.80
    seed: int = 0  # bootstrap resampling seed


@dataclass
class Config:
    run_dir: str
    model: ModelConfig = field(default_factory=ModelConfig)
    generation: GenConfig = field(default_factory=GenConfig)
    data: DataConfig = field(default_factory=DataConfig)
    screen: ScreenConfig = field(default_factory=ScreenConfig)
    trajectories: TrajectoryConfig = field(default_factory=TrajectoryConfig)
    events: EventConfig = field(default_factory=EventConfig)
    replay: ReplayConfig = field(default_factory=ReplayConfig)
    validation: ValidationConfig = field(default_factory=ValidationConfig)
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)
    answer_judge: AnswerJudgeConfig = field(default_factory=AnswerJudgeConfig)

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(
            run_dir=d["run_dir"],
            model=ModelConfig(**d.get("model", {})),
            generation=GenConfig(**d.get("generation", {})),
            data=DataConfig(**d.get("data", {})),
            screen=ScreenConfig(**d.get("screen", {})),
            trajectories=TrajectoryConfig(**d.get("trajectories", {})),
            events=EventConfig(**d.get("events", {})),
            replay=ReplayConfig(**d.get("replay", {})),
            validation=ValidationConfig(**d.get("validation", {})),
            analysis=AnalysisConfig(**d.get("analysis", {})),
            answer_judge=AnswerJudgeConfig(**d.get("answer_judge", {})),
        )

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        with open(path) as f:
            d = yaml.safe_load(f)
        judge = d.get("answer_judge", {})
        if judge.get("model_file"):
            if set(judge) != {"model_file"}:
                raise ValueError("Shared answer_judge.model_file cannot be combined with per-pilot judge overrides")
            judge_path = (Path(path).resolve().parent / judge["model_file"]).resolve()
            with judge_path.open() as f:
                shared = yaml.safe_load(f)
            if not isinstance(shared, dict) or not shared.get("model"):
                raise ValueError("Shared judge configuration must define a model")
            d["answer_judge"] = {**shared, "model_file": str(judge_path)}
        return cls.from_dict(d)

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def path(self) -> Path:
        return Path(self.run_dir)
