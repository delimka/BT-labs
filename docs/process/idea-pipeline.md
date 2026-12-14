# Idea Pipeline

## Lifecycle

```
discovered → researched → shortlisted → [G1 approval] → approved → product (products/<slug>/)
                                     ↘ rejected / parked
```

Each idea is one file in `ideas/`, named `<yyyy-mm-dd>-<slug>.md`, created from `docs/templates/idea-card.md`.
The `status` field in its front matter tracks the stage.

## Cadence (Stage 1)

- Researcher produces up to 10 idea cards per batch, deep-researches the top 3, and recommends at most 1.
- The Founder reviews only the recommendation and the two runners-up.
- Rejected ideas are kept with the reason. They prevent the same idea from coming back.

## Scoring rubric

Score each criterion from 1 (bad) to 5 (good). Weighted total is out of 5.

| Criterion | Weight | 5 means | 1 means |
|---|---|---|---|
| Demand evidence | 20% | Many sourced complaints, searches or forum threads | No evidence, only assumption |
| Willingness to pay | 20% | Competitors earn money; users ask for paid features | Everyone expects it free |
| Competition gap | 15% | Competitors are outdated, badly rated or missing key features | Strong, well-rated incumbents |
| Originality | 15% | Clear unique angle users would notice | Same as existing products |
| Build effort (inverse) | 10% | MVP in under 2 weeks of agent work | Needs months or a backend |
| Running cost (inverse) | 10% | Runs fully on device, zero cost | Needs servers or paid APIs |
| Founder edge | 10% | Founder knows the market, language or users | No special advantage |

**Thresholds:** below 3.0 reject; 3.0–3.7 park; above 3.7 shortlist.

## Kill criteria (any one rejects the idea)

- Requires a paid API, paid service or mandatory backend at this stage.
- Relies on scraping or using another company's content against its terms.
- Health, finance or legal advice that needs professional licensing.
- Targets children (children's data rules add significant compliance work).
- Clone or near-clone of an existing product.
