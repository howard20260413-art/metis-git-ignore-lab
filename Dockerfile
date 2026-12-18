FROM debian:stable-slim
RUN apt-get update && \
    apt-get install -y --no-install-recommends git curl ca-certificates python3 && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -s /bin/bash student && \
    useradd -r -s /usr/sbin/nologin gitweb

COPY setup_git_server.sh /tmp/setup.sh
RUN sed -i 's/\r$//' /tmp/setup.sh && bash /tmp/setup.sh && rm /tmp/setup.sh

# hook 要在初始 push 之後才安裝
COPY hooks/pre-receive /srv/git/team-app.git/hooks/pre-receive
COPY web/server.py /opt/git-web/server.py
RUN sed -i 's/\r$//' /srv/git/team-app.git/hooks/pre-receive /opt/git-web/server.py && \
    chmod 0755 /srv/git/team-app.git/hooks/pre-receive && \
    chown gitweb /opt/git-web/server.py && chmod 0400 /opt/git-web/server.py

# 網站目標會執行 CMD；Linux 主機目標用 student 登入
USER gitweb
EXPOSE 8080
CMD ["python3", "/opt/git-web/server.py"]
