FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev make git python3 python3-pip python3-venv valgrind libc6-dbg time procps fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY benchmarks/requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install -r /tmp/requirements.txt
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /project
CMD ["bash","reproduce.sh"]
