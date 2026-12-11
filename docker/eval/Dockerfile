# Minimal example runtime for isolated research tasks.
# Real entrypoints may need more dependencies.
# The launcher resolves and pins the built image ID before it freezes a task,
# so a rerun uses the same image.
FROM python:3.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir numpy==2.5.3 pandas==3.0.3 pyarrow==24.0.0 PyYAML==6.0.3 aiohttp==3.14.3
