# Final report (Phase 08)

`output/Project_24I-3009_24I-3181_24I-3077_C.pdf` is the one submission document (named by the brief's rule; cover details in `cover.json`,
logo `assets/fast-nuces-logo.png` from the university's website, unmodified): a self-contained PDF built
from the project documents (`docs/`), the new report sections (`src/`), the diagrams and the saved CI artifacts of the
final run on `main` (`evidence/phase08/ci-main-46267142724/`).

| Path | Content |
|---|---|
| `build.py` | Assembles the chapters and appendices, numbers sections, figures and tables, converts document references, renders the PDF (WeasyPrint) |
| `build.ps1` | `./report/build.ps1`: builds the image if needed and runs `build.py` |
| `Dockerfile` | `sqe-report:1`: pinned `python:3.13-slim` digest, WeasyPrint 69.0, Markdown 3.11.4, Pillow 13.0.0, poppler-utils |
| `style.css` | A4 layout, typography, running headers, page numbers, table and figure styles |
| `src/` | Front matter, Chapter 1 and 3 introductions, Chapter 7 figures, references |
| `diagrams/*.mmd`, `*.png` | Architecture, W1, W2, state model, CI pipeline, recovery sequence: Mermaid sources and the rendered PNGs |
| `figures/k6_p95.png` | k6 chart (`python report/k6_chart.py`) |
| `output/` | the PDF and `build_stats.json` (figure, table and image counts; unresolved figure references: none) |

Diagrams: `docker run --rm -u 1000 -v "<repo>/report/diagrams:/data" ghcr.io/mermaid-js/mermaid-cli/mermaid-cli@sha256:99c983b3ab4e14033f2880bc1b9de17e5090b4515dabd63fe9cf8c0ae6130956 -i /data/<name>.mmd -o /data/<name>.png -s 3 -b white -c /data/config.json`.

Checks made on every build: images exist, no figure reference without a figure; after the build the pages were
rendered and inspected, and a script checked that no content enters the page margins (Section 10 of the Phase 08
record in `docs/ai-use-log.md`).
