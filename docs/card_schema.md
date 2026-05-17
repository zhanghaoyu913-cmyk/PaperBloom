# Card Schema

## Card

```json
{
  "card_id": "uuid",
  "paper_id": "uuid",
  "type": "method",
  "title": "Action-Conditioned Latent Dynamics",
  "level": "core",
  "summary": "The model predicts future latent states conditioned on actions.",
  "why_it_matters": "This makes the representation useful for planning, not only perception.",
  "details": [
    "Encode observation into a latent state.",
    "Use action as an input to the dynamics model.",
    "Roll out future latent states for planning."
  ],
  "evidence": [
    {
      "chunk_id": "chunk_method_001",
      "page_start": 4,
      "page_end": 5,
      "section": "Method",
      "quote": "The transition model predicts the next latent state conditioned on the current state and action."
    }
  ],
  "related_cards": ["problem_action_effects", "experiment_planning"],
  "tags": ["world model", "latent dynamics", "planning"],
  "confidence": 0.89,
  "user_edited": false
}
```

## Card Types

```text
one_sentence_summary
background
problem
core_idea
method
architecture
formula
figure
experiment
ablation
result
limitation
future_work
personal_insight
review_question
```

## Graph Edge

```json
{
  "edge_id": "uuid",
  "paper_id": "uuid",
  "source_card_id": "problem_action_effects",
  "target_card_id": "method_latent_dynamics",
  "relation": "solved_by",
  "weight": 0.84
}
```

Allowed relations:

```text
motivates
solved_by
depends_on
improves
contrasts_with
validated_by
limited_by
inspires
```

## Review Item

```json
{
  "review_id": "uuid",
  "card_id": "method_latent_dynamics",
  "question_type": "multiple_choice",
  "question": "Why does the paper model dynamics in latent space instead of pixel space?",
  "choices": [
    "To reduce prediction complexity",
    "To remove action inputs",
    "To replace experiments",
    "To avoid using encoders"
  ],
  "answer": "To reduce prediction complexity",
  "difficulty": 2,
  "next_review_at": "2026-05-18T09:00:00Z",
  "memory_score": 0.72
}
```

## Quality Rules

- A card should express one idea.
- A card title should be specific enough to search.
- A summary should be plain language.
- A method card should include mechanism, not just a name.
- An experiment card should mention setting, metric, baseline, or conclusion.
- A limitation card should describe a concrete failure mode.
- A personal insight card must include the configured research profile.
- A low-confidence card is acceptable if the UI makes that status clear.

