# ============================================================
#  app.py — The heart of the application
#
#  This file does three things:
#    1. Defines the DATABASE MODELS (what the tables look like in Python)
#    2. Defines the ROUTES (what URL shows what page)
#    3. Starts the server
#
#  When Flask receives a URL like /stickers, it runs the matching
#  function below, fetches data from MySQL, and renders an HTML template.
# ============================================================

import os
from flask import Flask, render_template, request, abort
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

# Load the secret settings from the .env file
load_dotenv()

# ── Create the Flask app ──────────────────────────────────────
app = Flask(__name__)

# Tell Flask where the database is (read from .env)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')

# Disable a feature we don't need (saves memory)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Secret key for session security
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key')

# Create the SQLAlchemy object — this is what talks to MySQL
db = SQLAlchemy(app)


# ============================================================
#  DATABASE MODELS
#
#  A "model" is a Python class that maps to a database table.
#  Each attribute = one column in the table.
#  SQLAlchemy reads these and knows how to build/query the tables.
# ============================================================

# The "bridge" table for the sticker ↔ tag many-to-many relationship.
# This is just a plain db.Table, not a full model class,
# because we never query it directly — SQLAlchemy handles it automatically.
sticker_tags = db.Table(
    'sticker_tags',
    db.Column('sticker_id', db.Integer, db.ForeignKey('stickers.id'), primary_key=True),
    db.Column('tag_id',     db.Integer, db.ForeignKey('tags.id'),     primary_key=True)
)


class Category(db.Model):
    """
    Represents one row in the 'categories' table.
    Example: id=1, name='Anime'
    """
    __tablename__ = 'categories'

    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    # 'relationship' lets us do category.stickers to get all stickers in this category
    # backref='category' means each Sticker object will also have a .category property
    stickers = db.relationship('Sticker', backref='category', lazy=True)

    def __repr__(self):
        # Makes debugging easier — print(category) shows something useful
        return f'<Category {self.name}>'


class Tag(db.Model):
    """
    Represents one row in the 'tags' table.
    Example: id=1, tag_name='cute'
    """
    __tablename__ = 'tags'

    id       = db.Column(db.Integer, primary_key=True)
    tag_name = db.Column(db.String(100), nullable=False, unique=True)

    def __repr__(self):
        return f'<Tag {self.tag_name}>'


class Sticker(db.Model):
    """
    Represents one row in the 'stickers' table.
    This is the main model — everything revolves around it.
    """
    __tablename__ = 'stickers'

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image_url   = db.Column(db.String(500))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    created_at  = db.Column(db.DateTime, server_default=db.func.now())

    # Many-to-many: one sticker has many tags, one tag has many stickers
    # 'secondary=sticker_tags' tells SQLAlchemy to use the bridge table
    tags = db.relationship('Tag', secondary=sticker_tags, backref='stickers', lazy=True)

    def __repr__(self):
        return f'<Sticker {self.title}>'


# ============================================================
#  ROUTES
#
#  A "route" connects a URL to a Python function.
#  When someone visits /stickers, Flask runs the stickers() function.
#  That function fetches data from MySQL, then renders an HTML template.
# ============================================================

@app.route('/')
def index():
    """
    HOME PAGE  →  URL: /
    Shows featured stickers and all categories in the sidebar.
    """
    # Fetch the 6 most recently added stickers for the "featured" section
    # .order_by(Sticker.created_at.desc()) = newest first
    # .limit(6) = only 6 results
    featured = Sticker.query.order_by(Sticker.created_at.desc()).limit(6).all()

    # Fetch all categories for the navigation/sidebar
    categories = Category.query.order_by(Category.name).all()

    # render_template() finds the file in /templates and fills in the variables
    return render_template('index.html', featured=featured, categories=categories)


@app.route('/stickers')
def stickers():
    """
    GALLERY PAGE  →  URL: /stickers
    Shows all stickers. Supports filtering by category and searching by name/tag.

    URL examples:
      /stickers                    → all stickers
      /stickers?category=2         → only Gaming stickers
      /stickers?q=cute             → stickers with "cute" in title or tag
      /stickers?category=2&q=pixel → both filters at once
    """
    # Read filter parameters from the URL query string
    # request.args.get() returns None if the parameter isn't in the URL
    search_query  = request.args.get('q', '').strip()       # e.g. "cute"
    category_id   = request.args.get('category', type=int)  # e.g. 2

    # Start with all stickers — we'll narrow it down with filters below
    query = Sticker.query

    # Apply category filter if one was selected
    if category_id:
        query = query.filter(Sticker.category_id == category_id)

    # Apply search filter if the user typed something
    if search_query:
        # Search stickers whose TITLE contains the query (case-insensitive)
        title_match = Sticker.title.ilike(f'%{search_query}%')

        # Also search stickers that have a TAG matching the query
        tag_match = Sticker.tags.any(Tag.tag_name.ilike(f'%{search_query}%'))

        # .filter(X | Y) = show results matching title OR tag
        query = query.filter(title_match | tag_match)

    # Execute the query and get all results
    all_stickers = query.order_by(Sticker.created_at.desc()).all()

    # Also fetch categories for the filter sidebar
    categories = Category.query.order_by(Category.name).all()

    return render_template(
        'stickers.html',
        stickers=all_stickers,
        categories=categories,
        search_query=search_query,
        active_category=category_id
    )


@app.route('/stickers/<int:sticker_id>')
def sticker_detail(sticker_id):
    """
    STICKER DETAIL PAGE  →  URL: /stickers/3
    Shows one sticker's full details: image, description, category, tags.

    <int:sticker_id> in the URL means Flask will extract the number
    and pass it to this function as the sticker_id argument.
    """
    # get_or_404() fetches the sticker by ID.
    # If no sticker with that ID exists, it automatically returns a 404 error page.
    sticker = Sticker.query.get_or_404(sticker_id)

    # Fetch other stickers in the same category (for "related stickers" section)
    related = Sticker.query.filter(
        Sticker.category_id == sticker.category_id,
        Sticker.id != sticker_id  # exclude the current sticker
    ).limit(4).all()

    return render_template('sticker_detail.html', sticker=sticker, related=related)


@app.route('/category/<int:category_id>')
def category(category_id):
    """
    CATEGORY PAGE  →  URL: /category/1
    A shortcut that redirects to the gallery filtered by category.
    """
    # Redirect to the stickers gallery with the category filter applied
    from flask import redirect, url_for
    return redirect(url_for('stickers', category=category_id))


@app.route('/about')
def about():
    """ ABOUT PAGE  →  URL: /about """
    return render_template('about.html')


@app.route('/contact')
def contact():
    """ CONTACT PAGE  →  URL: /contact """
    return render_template('contact.html')


# ============================================================
#  START THE SERVER
#
#  debug=True means:
#    - The server auto-restarts when you save a file
#    - Detailed error pages show in the browser
#  NEVER use debug=True in production (it's a security risk).
# ============================================================
if __name__ == '__main__':
     with app.app_context():
        db.create_all()

        app.run(debug=True)
