from datetime import datetime, timezone
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# initialize Flask app
app = Flask(__name__)

# configure database, use SQLite, store in site.db
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"

#create database object
db = SQLAlchemy(app)

# create database models
class Search(db.Model):
    """Stores the URL the user wants to scrape."""
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(2000), nullable=False)

    # store timestamp of when search was created
    searched_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # link to Image table
    # 'backref': any Image can do 'image.search' to see which search it belongs to
    # cascade='all, delete': if a search is deleted, all its images are deleted too
    images = db.relationship('Image', backref='search', cascade='all, delete')

class Image(db.Model):
    """Stores the downloaded image information."""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(500), nullable=False)
    original_url = db.Column(db.String(2000))
    alt_text = db.Column(db.String(500), default='')

    # link Image to Search table
    search_id = db.Column(db.Integer, db.ForeignKey('search.id'), nullable=False)
    