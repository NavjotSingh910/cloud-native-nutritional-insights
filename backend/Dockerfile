# backend/Dockerfile (simple)
FROM python:3.10-slim

# avoid prompts during apt
ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# copy only what's needed for install first (leverage build cache)
COPY requirements.txt .

RUN pip install --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# copy rest of backend code
COPY . /app

# create a non-root user to run the program (best practice)
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# default command - runs the analysis and writes to ./output
CMD ["python3", "data_analysis.py"]
