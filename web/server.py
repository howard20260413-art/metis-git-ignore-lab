import html
import os
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

REPO = "/srv/git/team-app.git"
CLONE_URL = "http://www.git.local:8080/team-app.git"
FLAG = "FLAG{gitignore_and_rm_cached_done}"


def git(*args):
    r = subprocess.run(["git", f"--git-dir={REPO}", *args], capture_output=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


class Handler(BaseHTTPRequestHandler):
    def git_http(self):
        url = urlparse(self.path)
        env = dict(os.environ, GIT_PROJECT_ROOT="/srv/git", GIT_HTTP_EXPORT_ALL="1",
                   REMOTE_USER="student", REQUEST_METHOD=self.command,
                   PATH_INFO=url.path, QUERY_STRING=url.query,
                   CONTENT_TYPE=self.headers.get("Content-Type", ""),
                   CONTENT_LENGTH=self.headers.get("Content-Length", "0"),
                   HTTP_CONTENT_ENCODING=self.headers.get("Content-Encoding", ""),
                   GIT_PROTOCOL=self.headers.get("Git-Protocol", ""))
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        out = subprocess.run(["git", "http-backend"], input=body, env=env, capture_output=True).stdout
        head, _, data = out.partition(b"\r\n\r\n")
        headers = dict(line.split(": ", 1) for line in head.decode().splitlines())
        self.send_response(int(headers.pop("Status", "200").split()[0]))
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        self.git_http()

    def do_GET(self):
        if self.path.startswith("/team-app.git/"):
            return self.git_http()
        q = parse_qs(urlparse(self.path).query)
        files = git("ls-tree", "-r", "--name-only", "main").split("\n")
        files = [f for f in files if f]
        name = q.get("file", ["README.md"])[0]
        if name not in files:
            name = "README.md"
        links = "".join(f'<li><a href="?file={html.escape(f)}">{html.escape(f)}</a></li>' for f in files)
        if os.path.exists("/srv/git/passed"):
            status = (f"<p class=ok>main 已清理乾淨。</p><p>通關憑證：<code>{FLAG}</code></p>"
                      "<p>提醒：密碼仍留在 Git 歷史紀錄裡，實務上必須立刻更換密碼。</p>")
        else:
            status = "<p>main 尚未通過檢查。</p>"
        page = f"""<!DOCTYPE html>
<html lang="zh-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>team-app</title>
<style>:root{{color-scheme:light dark}}body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem}}
pre{{border:1px solid #8886;border-radius:6px;padding:1rem;overflow:auto}}.ok{{color:#2a8a4a}}</style></head>
<body><h1>team-app</h1><p>Clone 路徑：<code>{CLONE_URL}</code></p>
<h3>main 目前追蹤的檔案</h3><ul>{links}</ul>
<h3>{html.escape(name)}</h3><pre>{html.escape(git("show", "main:" + name)[:4000])}</pre>
<h3>檢查狀態</h3>{status}</body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
