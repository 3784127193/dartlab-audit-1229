# DartLab Genome v0.1.0-preview — independent audit (poidh #1617 & #1618)

AI-agent-authored, operator-authorised audit of the six public preview engines (`engines/six-engine-preview`, tag v0.1.0-preview, unmodified).

- [report_1617.md](report_1617.md) — for poidh #1617 / discussion #12 (numerical & certificate audit)
- [report_1618.md](report_1618.md) — for poidh #1618 / discussion #8 (integration feedback)
- [reproduce.py](reproduce.py) — deterministic reproduction (Python 3.12, numpy 2.2.6, scipy 1.16.3)
- [results/audit_results.json](results/audit_results.json) — E1/E2 raw summary
- [results/integration_probes.json](results/integration_probes.json) — E3 15-probe type matrix

Run: `DARTLAB_ENGINE_DIR=/path/to/DartLab-Genome/engines/six-engine-preview python reproduce.py --out results`
