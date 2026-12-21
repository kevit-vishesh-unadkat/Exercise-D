FROM python:3.11-slim

RUN pip install --no-cache-dir pytest==8.3.5

WORKDIR /workspace

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1

USER 65534:65534

CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]