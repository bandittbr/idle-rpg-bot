# How to publish this repo to GitHub

The repo is already `git init`ed with 6 clean commits on `main`.

## 1) Create an empty repo on GitHub

Go to <https://github.com/new>:

- Repository name: `idle-rpg-bot` (or your choice)
- Do **NOT** tick "Initialize with README / .gitignore / license"

Copy the URL it gives you, e.g. `https://github.com/YOUR_USER/idle-rpg-bot.git`.

## 2) Push from your machine

```bash
unzip idle-rpg-bot.zip
cd idle-rpg-bot

git remote add origin https://github.com/YOUR_USER/idle-rpg-bot.git
git push -u origin main
```

If you prefer SSH:

```bash
git remote add origin git@github.com:YOUR_USER/idle-rpg-bot.git
git push -u origin main
```

## 3) (Optional) Enable Actions

CI is already wired at `.github/workflows/ci.yml`. It runs pytest on every push.
Nothing to configure — GitHub picks it up automatically after the first push.

## 4) Local dev

```bash
cp .env.example .env      # fill BOT_TOKEN etc.
docker compose up -d postgres redis
psql "$DATABASE_URL" -f migrations/001_init.sql
psql "$DATABASE_URL" -f migrations/002_seed.sql
pip install -r requirements.txt
python -m src.main
```
