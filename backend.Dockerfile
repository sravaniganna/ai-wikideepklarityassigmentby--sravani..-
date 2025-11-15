FROM python:3.11-slim

# set workdir
WORKDIR /app

# system deps (if any)
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

# copy backend
COPY backend/ ./backend/
WORKDIR /app/backend

# create venv (optional) and install requirements
RUN python -m pip install --upgrade pip
RUN pip install -r requirements.txt

# expose port
EXPOSE 8000

# run uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
