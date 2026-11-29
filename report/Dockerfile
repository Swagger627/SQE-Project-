# Report build image: WeasyPrint (CSS paged media -> PDF with bookmarks, page-numbered contents, selectable text),
# Python-Markdown and Pillow on the pinned Python image used in Phase 06, plus poppler-utils for the PDF checks.
FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-dejavu-core fonts-liberation2 poppler-utils \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "weasyprint==69.0" "markdown==3.11.4" "pillow==13.0.0"
WORKDIR /work
