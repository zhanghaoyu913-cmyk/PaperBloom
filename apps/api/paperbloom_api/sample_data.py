from __future__ import annotations

from .schemas import Card, Evidence, PaperDocument, PaperSection


SAMPLE_PAPER = PaperDocument(
    paper_id="paper_world_model_demo",
    title="Action-Conditioned Latent World Models for Robot Planning",
    authors=["Demo Author", "PaperBloom Team"],
    abstract=(
        "This demo paper studies how action-conditioned latent dynamics can help a robot "
        "predict future states for planning."
    ),
    sections=[
        PaperSection(
            section_id="sec_intro",
            title="Introduction",
            page_start=1,
            page_end=2,
            content="Visual models understand observations but often do not model how actions change the world.",
        ),
        PaperSection(
            section_id="sec_method",
            title="Method",
            page_start=3,
            page_end=5,
            content="The model encodes observations into latent states and predicts next latent states conditioned on actions.",
        ),
        PaperSection(
            section_id="sec_experiments",
            title="Experiments",
            page_start=6,
            page_end=8,
            content="The method is evaluated on manipulation tasks against imitation learning and model-free RL baselines.",
        ),
    ],
)


SAMPLE_CARDS = [
    Card(
        card_id="card_problem_action_effects",
        paper_id=SAMPLE_PAPER.paper_id,
        type="problem",
        title="Visual understanding is not enough for control",
        level="core",
        summary="The paper targets the gap between recognizing observations and predicting how actions change future states.",
        why_it_matters="Robot planning requires action effects, not just static visual features.",
        details=[
            "The key problem is action-conditioned prediction.",
            "Static image understanding cannot directly support closed-loop planning.",
        ],
        evidence=[
            Evidence(
                chunk_id="chunk_intro_001",
                page_start=1,
                page_end=2,
                section="Introduction",
                quote="Visual models understand observations but often do not model how actions change the world.",
            )
        ],
        tags=["robot planning", "action effects"],
        confidence=0.88,
    ),
    Card(
        card_id="card_method_latent_dynamics",
        paper_id=SAMPLE_PAPER.paper_id,
        type="method",
        title="Action-conditioned latent dynamics",
        level="core",
        summary="The method predicts future latent states from the current latent state and a candidate action.",
        why_it_matters="Latent prediction is cheaper and more useful for planning than pixel-level rollout.",
        details=[
            "Encode observations into compact latent states.",
            "Condition the transition model on the action.",
            "Use latent rollout to compare possible future trajectories.",
        ],
        evidence=[
            Evidence(
                chunk_id="chunk_method_001",
                page_start=3,
                page_end=5,
                section="Method",
                quote="The model encodes observations into latent states and predicts next latent states conditioned on actions.",
            )
        ],
        tags=["world model", "latent dynamics", "planning"],
        confidence=0.91,
    ),
    Card(
        card_id="card_experiment_manipulation",
        paper_id=SAMPLE_PAPER.paper_id,
        type="experiment",
        title="Manipulation benchmark comparison",
        level="detail",
        summary="The paper compares the world model against imitation learning and model-free reinforcement learning baselines.",
        why_it_matters="The comparison tests whether latent dynamics improve planning-relevant behavior.",
        details=[
            "Tasks involve robot manipulation.",
            "Baselines include imitation learning and model-free RL.",
            "The key question is whether prediction quality transfers to control.",
        ],
        evidence=[
            Evidence(
                chunk_id="chunk_exp_001",
                page_start=6,
                page_end=8,
                section="Experiments",
                quote="The method is evaluated on manipulation tasks against imitation learning and model-free RL baselines.",
            )
        ],
        tags=["manipulation", "baseline", "evaluation"],
        confidence=0.84,
    ),
    Card(
        card_id="card_limitation_error_accumulation",
        paper_id=SAMPLE_PAPER.paper_id,
        type="limitation",
        title="Long-horizon rollout may accumulate error",
        level="detail",
        summary="Prediction errors can compound when the model rolls out many latent steps.",
        why_it_matters="Planning quality can collapse if the imagined trajectory drifts away from real dynamics.",
        details=[
            "Short-horizon prediction can look accurate while long-horizon planning fails.",
            "This suggests the need for uncertainty or replanning.",
        ],
        evidence=[
            Evidence(
                chunk_id="chunk_discussion_001",
                page_start=8,
                page_end=9,
                section="Discussion",
                quote="Long rollouts remain sensitive to compounding model errors.",
            )
        ],
        tags=["limitation", "rollout", "uncertainty"],
        confidence=0.72,
    ),
]

