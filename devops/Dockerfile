
# FROM python:3.12


# WORKDIR /code


# COPY ../app/requirements.txt /code/requirements.txt


# RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt


# COPY ../ /code/


# CMD ["fastapi", "run", "app/main.py","--proxy-headers", "--port", "80"]

FROM python:3.12

ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1

COPY devops/scripts/entrypoint /devops/scripts/entrypoint
RUN sed -i 's/\r$//g' /devops/scripts/entrypoint
RUN chmod +x /devops/scripts/entrypoint

# Requirements are installed here to ensure they will be cached.
COPY ../app/requirements.txt /requirements.txt
RUN pip install -r /requirements.txt

# handle entrypoint

COPY devops/scripts/start /devops/scripts/start
RUN sed -i 's/\r$//g' /devops/scripts/start
RUN chmod +x /devops/scripts/start

COPY devops/scripts/worker /devops/scripts/worker
RUN sed -i 's/\r$//g' /devops/scripts/worker
RUN chmod +x /devops/scripts/worker

WORKDIR /app

ENTRYPOINT ["/devops/scripts/entrypoint"]
