# TACO: Reading Notes

## Basic Information

- Title: Steering Vision-Language-Action Models as Anti-Exploration: A Test-Time Scaling Approach.
- arXiv: 2512.02834v1, submitted 2025-12-02. No venue is listed in the retrieved metadata.
- Affiliations: China Telecom Institute of AI, USTC, Tsinghua University, HKUST.
- Input: observations (images and robot state), language instruction, sampled noise. Output: one selected action chunk.
- Official code: https://github.com/breez3young/TACO
- Code already available at ../../analysis/taco_oft/source/TACO; released model links are in its README.
- Local materials: paper.pdf, source/, paper.tex, paper.txt, figures/, meta.json.

## Reading Map

| Topic | Main point | Source | Code |
|---|---|---|---|
| Motivation | Noise-dependent failures motivate action selection | Section 1, Figure 1; paper.tex:18 | README.md |
| Architecture | Frozen VLA supplies action-conditioned features to CFN | Section 4.2, Figure 2; paper.tex:149 | third_party/lerobot/src/lerobot/policies/pi05/modeling_pi05.py:1034 |
| Training | Search for demonstration-aligned features, then fit random targets | Sections 3, 4.2, Appendix D/E; paper.tex:70,149,561 | scripts/collect_inernal_representation/pi05_robotwin2/collect.py:135; cfn/cfn/cfn_net.py:136 |
| Data | Demonstration triplets become selected feature/random-target pairs | Appendix D; paper.tex:561 | cfn/cfn/feature_dataset.py:66 |
| Inference | Sample M candidates, score, select maximum pseudo-count | Section 4.3, Appendix A; paper.tex:181,469 | third_party/lerobot/src/lerobot/policies/pi05/modeling_pi05.py:1360 |
| Example | Select a paper-ball grasp trajectory | Figure 2; Appendix G | Follow-up walkthrough |
| Evaluation | RoboTwin and real-world success rates | Tables 1/3 and Figure 5 | Reported results, not reproduced here |

## Innovations and Method Overview

![Official overview](figures/overview.png)

1. Interpret VLA inference instability through offline-RL anti-exploration: prefer actions supported by successful demonstrations.
2. Reuse the frozen VLA's action-conditioned internal features for a lightweight CFN verifier. CFN itself predates TACO (Lobel et al., 2023).
3. High-Fidelity Feature Search constructs useful verifier training features: generate N predictions for each demonstration, retain the feature whose predicted action minimizes L2 distance to the expert action.
4. Share the observation/language KV cache across candidate generation. Action denoising still incurs additional compute.

Offline process: downstream SFT -> freeze VLA -> feature search -> train CFN.
Online process: observe -> sample M action chunks/features -> score -> execute selected chunk -> observe again.

CFN training uses random targets c in {-1,+1}^d and squared-error loss:

```text
L = mean(||f(h) - c||^2)
score(h) proportional to 1 / ||f(h)||^2
```

In an ideal repeated-input setting, m independent random targets average toward zero, with expected squared output norm d/m. This motivates a pseudo-count; it is not an exact visitation count or calibrated success probability for continuous neural representations. A frozen random prior helps initialize unseen features with low counts. The public dataset fixes the random target by sample index.

For pi0/pi0.5 the paper uses a 1024-dimensional feature from the first action token in the final action-expert layer; the public pi05 code uses suffix_out[:, 0]. The example CFN configuration has 20 output dimensions and hidden width 1536 (Appendix D, Table 6).

## Qualifications and Source Checks

- Section 4.1 assumes demonstration density correlates with task success, using a contextual-bandit simplification. This is not a universal equivalence between density and long-horizon task value.
- Novel useful actions can be disfavored; frequent undesirable demonstrations can be favored. Selection cannot recover a good action absent from the sampled set.
- TACO requires offline CFN training. Inference is gradient-free and keeps the base VLA fixed.
- Section 4.2 describes noisy-expert feature search; the Robotwin2 pi05 collection code generates candidates from fixed Gaussian noise and chooses the closest prediction. Appendix D specifies 100% noise for Robotwin2, versus 10% noise and one denoising step for Robotwin1.
- Appendix E.2 says frequent features have "larger norms", contradicting Equation 9 and the inverse-count derivation. Treat that sentence as a likely wording error: smaller squared output norm means higher pseudo-count.
- The 73.2% inference-time reduction is relative to naive multi-candidate inference at M=32, not single-candidate VLA inference.
- Reported results: RoboTwin1 pi0 32.2% -> 41.3% (Table 1); RoboTwin2 pi0.5 59.3% -> 64.0% (Table 3); real-world average 40% -> 56% (Figure 5). Gains are percentage points.
- Auto-crops for Figure 6 and some tables include neighboring material; use source figure PDFs or repair crops before showing those items. The official overview PNG was visually inspected.

## Questions

- User request (2026-11-02): Explain the paper's innovations and method.
- Covered: problem, contributions, offline feature search, CFN intuition, online selection, assumptions and limits. A detailed numerical CFN walkthrough is a useful next step.
