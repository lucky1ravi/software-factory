# Linux with all that the factory's Python tests need, for scripts/tests.sh.
# The browser has to fit the "playwright" package, so the script passes that version.
ARG PLAYWRIGHT
FROM mcr.microsoft.com/playwright:v${PLAYWRIGHT}-noble
RUN apt-get update -qq \
    && apt-get install -y -qq --no-install-recommends git python3-venv python3-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-dev.txt requirements-scan.txt /tmp/
# The two files may come from Windows, with its line ends.
RUN sed -i 's/\r$//' /tmp/requirements-dev.txt /tmp/requirements-scan.txt \
    && python3 -m venv /opt/py \
    && /opt/py/bin/pip install --quiet --no-cache-dir --require-hashes \
        -r /tmp/requirements-dev.txt \
    && python3 -m venv /opt/scan \
    && /opt/scan/bin/pip install --quiet --no-cache-dir --require-hashes \
        -r /tmp/requirements-scan.txt
# One name for the browser, whatever its build number is.
RUN ln -s "$(ls /ms-playwright/chromium-*/chrome-linux*/chrome | head -1)" /opt/chromium
