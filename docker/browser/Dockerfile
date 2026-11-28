# Phase 05 browser tests: Playwright 1.65.1 with its bundled Chromium, axe-core and Lighthouse (pinned by package-lock.json).
FROM mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579
# scrot captures the whole virtual screen (Xvfb, already in the base image): the evidence screenshots show the real
# browser window, including its tab bar and address bar, exactly as a manual full-screen screenshot would.
RUN apt-get update && apt-get install -y --no-install-recommends scrot && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/sqe
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund && npx playwright --version
ENV NODE_PATH=/opt/sqe/node_modules PATH=/opt/sqe/node_modules/.bin:$PATH
WORKDIR /work
