#!/bin/bash
set -e
REPO=/srv/git/team-app.git
git init --bare --initial-branch=main "$REPO"
git config --system user.name "New Member"
git config --system user.email "member@metis.local"
git --git-dir="$REPO" config receive.autogc false

TMP=$(mktemp -d)
cd "$TMP"
git init --initial-branch=main
mkdir -p src config logs __pycache__ tmp
cat > README.md <<'MD'
# team-app

## 專案結構
- src/app.py：主程式
- config/settings.json：設定檔

## 版本控制規定
- 密碼、金鑰等機密檔案**不可**進入版本控制。
- 執行時產生的紀錄檔、快取、暫存檔**不可**進入版本控制。
- 這些檔案要留在自己的電腦上，但 Git 不該追蹤它們。
MD
printf 'import os\nprint("DB password length:", len(os.getenv("DB_PASSWORD", "")))\n' > src/app.py
printf '{ "app_name": "team-app", "env": "staging" }\n' > config/settings.json
printf 'DB_USER=admin\nDB_PASSWORD=Sup3rS3cret!2026\n' > .env
printf '2026-12-01 10:00:01 INFO start\n2026-12-01 10:00:05 ERROR timeout\n' > logs/app.log
printf 'fake bytecode\n' > __pycache__/app.cpython-311.pyc
printf 'fake ds store\n' > .DS_Store
printf 'cache data\n' > tmp/cache.dat
git add -A
git commit -m "wip: 先傳上來再說"
git push "$REPO" main
cd /
rm -rf "$TMP"
chown -R gitweb:gitweb "$REPO"
chown gitweb:gitweb /srv/git
