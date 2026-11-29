<#
Build the final report PDF (Phase 08).

  ./report/build.ps1            builds report/output/Project_24I-3009_24I-3181_24I-3077_C.pdf (name from report/cover.json)

Uses the image sqe-report:1 (report/Dockerfile: pinned Python image, WeasyPrint 69.0, Markdown 3.11.4, Pillow 13.0.0,
poppler-utils) and report/build.py. The diagrams in report/diagrams/*.png are rendered from the *.mmd sources with the
Mermaid CLI image (see report/README.md); the k6 chart in report/figures/ with report/k6_chart.py.
#>
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot/..").Path
docker image inspect sqe-report:1 *> $null
if ($LASTEXITCODE -ne 0) { docker build -t sqe-report:1 (Join-Path $repo 'report') }
docker run --rm -v "${repo}:/work" sqe-report:1 python report/build.py
exit $LASTEXITCODE
