# Calibration +10 — research v0.4 (2026-12-25)

**Not approved for production.** Main character has 100 potential points at level 1, +10/level = 1590 at 150. Core arithmetic, full evasion/defense, free allocation, ranges, school/skill topology and source files unchanged.

## Reproducible screening
- Frozen baseline: data/combat/Chibi_Combat_Balance_Profile_v0.2.json applied with +10 via research/potential10/audit.py.
- 3510 nominal simulations per profile/seed; 990 cells (sparse team positions, not comparable to full report). Screening does not run mirrored battles. Six levels, 45 pairs, six builds, both elemental conditions for duels, one sampled matched-team slot per pair.
- Round 1–4: training seed 5101, independent holdout 6101; 24,570 simulations. Best training round 1 objective 0.229368 vs 0.232620; holdout objective worsened from 0.247531 to 0.255238, duel flags 368→392, formation 189→186; level 150 preset elemental ≤5s 5/45→7/45. Reject.
- Targeted experiment: 17,550 simulations, training seed 5201, independent holdout 6201. Select moderate variant by training objective and non-worsening level 150 burst. Holdout objective 0.245446→0.245958 (worse), duel flags 367→380, team flags 186→182; level 90 burst 2/45→1/45, level 120 unchanged 2/45, level 150 5/45→4/45. Reject for release. Tier nominal single-target coefficient increases >=2% per tier by projection; this is not sufficient to guarantee practical tier progression.
- Total new empirical screening: 42,120 nominal simulations. No mirror inference from screening. Exact configurations and results in screening.json and candidate.json.
- Reason to run complete diagnostic despite rejection: sparse team sampling cannot reveal all five positions; medium variant has improved burst and team flags but worse solo. Full independent test (seeds 7101–7106) checks 27,540 nominal + 27,540 mirrored battles per profile, total 110,160, with 1,020 cells/54 per cell. This is a diagnostic, not deployment or automatic approval.

## Next acceptance gates
- No allocation invariant or mirrored mismatch.
- Preset elemental <=5s at each tier <=5%; document other builds separately.
- Duel flags outside 35–65% and team outside 30–70% must improve materially across independent seeds, with no major new branch or seat outlier; distinguish intended elemental/build counters from arbitrary positional imbalance.
- Verify all tiers' actual effect and nominal progression and extreme allocations separately; preserve 0 damage and 100% evasion when earned.
- Reject any candidate that does not satisfy checks; report findings. No forced minimum damage or evasion cap, no production promotion without review.
