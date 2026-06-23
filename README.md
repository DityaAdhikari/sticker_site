# StickerDrop — Setup Guide

## What you need installed
- XAMPP (Apache + MySQL running)
- Python 3.9+
- pip (comes with Python)

---

## Step 1 — Set up the database

1. Open XAMPP Control Panel → click **Start** next to MySQL
2. Open your browser → go to `http://localhost/phpmyadmin`
3. Click **SQL** tab at the top
4. Open `database.sql` from this project folder
5. Copy everything and paste it into the SQL box
6. Click **Go**

You should now see a `sticker_site` database with 4 tables and 12 sample stickers.

---

## Step 2 — Install Python packages

Open a terminal (Command Prompt or PowerShell) in this project folder:

```
pip install -r requirements.txt
```

This installs:
- `flask` — the web framework
- `flask-sqlalchemy` — connects Flask to MySQL
- `pymysql` — the MySQL driver Python uses
- `python-dotenv` — reads your .env file

---

## Step 3 — Check your .env file

Open `.env` and make sure this line is correct:

```
DATABASE_URL=mysql+pymysql://root:@localhost/sticker_site
```

- `root` = your MySQL username (XAMPP default)
- `:` then nothing = no password (XAMPP default has no password)
- If you set a MySQL password in XAMPP, put it after the colon: `root:yourpassword@`

---

## Step 4 — Run the app

```
python app.py
```

Open your browser → `http://127.0.0.1:5000`

---

## Project structure

```
sticker_site/
│
├── app.py              ← Flask app: models + routes (READ THIS FIRST)
├── database.sql        ← Run this in phpMyAdmin to create tables + data
├── requirements.txt    ← Python packages to install
├── .env                ← Your database password (never share this)
│
├── templates/          ← HTML pages (Jinja2 templates)
│   ├── base.html       ← Master layout (navbar, footer)
│   ├── index.html      ← Homepage
│   ├── stickers.html   ← Gallery with search + filter
│   ├── sticker_detail.html ← Single sticker page
│   ├── about.html
│   └── contact.html
│
└── static/
    ├── css/style.css   ← All visual styling
    ├── js/script.js    ← Browser interactivity
    └── images/         ← Put your real sticker images here
```

---

## Adding your own stickers

### Option A — phpMyAdmin (easiest)
1. Go to `http://localhost/phpmyadmin`
2. Select `sticker_site` database → `stickers` table
3. Click **Insert** → fill in title, description, image_url, category_id

### Option B — Put images in the project
1. Copy your image file to `static/images/my-sticker.png`
2. In the database, set `image_url` to `/static/images/my-sticker.png`

---

## How the code connects

```
Browser  →  Flask route in app.py  →  MySQL query  →  Jinja2 template  →  HTML to browser
```

1. You visit `/stickers?q=cute`
2. Flask runs the `stickers()` function in `app.py`
3. SQLAlchemy builds a MySQL query with the search filter
4. Results are passed to `stickers.html`
5. Jinja2 fills in `{{ sticker.title }}` etc. and sends the finished HTML
