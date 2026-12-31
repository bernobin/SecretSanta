FROM python:3.13-slim

COPY requirements.txt /tmp
RUN pip install -r /tmp/requirements.txt

COPY . /SecretSanta/
WORKDIR /SecretSanta
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "apps.fastapi_app:app", "--host", "0.0.0.0", "--port", "80", "--reload"]