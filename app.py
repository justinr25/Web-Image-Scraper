from datetime import datetime, timezone
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
from flask import render_template, request, redirect, url_for, flash
from utils import scrape_images


# initialize Flask app
app = Flask(__name__)

# add secret key (required for flash popup messages)
app.secret_key = 'secret-key'

# configure database, use SQLite, store in site.db
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'

#create database object
db = SQLAlchemy(app)

# create database models
class Search(db.Model):
    """Stores the URL the user wants to scrape."""
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(2000), nullable=False)

    # store timestamp of when search was created
    searched_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # link to Image table (optional)
    # 'backref': any Image can do 'image.search' to see which search it belongs to
    # cascade='all, delete': if a search is deleted, all its images are deleted too
    images = db.relationship('Image', backref='search', cascade='all, delete')

class Image(db.Model):
    """Stores the downloaded image information."""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(500), nullable=False)
    original_url = db.Column(db.String(2000))
    alt_text = db.Column(db.String(500), default='')

    # link Image to Search table (required)
    search_id = db.Column(db.Integer, db.ForeignKey('search.id'), nullable=False)
    
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        # grab URL from form
        url = request.form.get('url')
        if not url:
            flash('Please enter a URL.', 'error')
            return render_template('home.html')
        
        try:
            # save the search to the database
            search = Search(url=url)
            db.session.add(search)
            db.session.commit()

            # scrape the images
            images_dir = os.path.join(app.root_path, 'static', 'images')
            downloaded = scrape_images(url, images_dir)

            # save the downloaded images to the database
            for img_data in downloaded:
                image = Image(
                    filename=img_data['filename'],
                    original_url=img_data['original_url'],
                    alt_text=img_data['alt_text'],
                    search_id=search.id
                )
                db.session.add(image)
            db.session.commit()

            flash(f"Downloaded {len(downloaded)} images!", "success")
            return redirect(url_for("results", search_id=search.id))
        except:
            flash("Could not scrape that URL.", "error")
            return render_template("home.html")
    
    return render_template('home.html')

@app.route('/results/<int:search_id>')
def results(search_id):
    # if the ID doesn't exist, show a 404 page
    search = db.get_or_404(Search, search_id)
    return render_template('results.html', search=search)

@app.route('/history')
def history():
    # get all searches, newest first
    searches = Search.query.order_by(Search.searched_at.desc()).all()
    return render_template('history.html', searches=searches)

@app.route('/delete/<int:search_id>', methods=['POST'])
def delete(search_id):
    search = db.get_or_404(Search, search_id)
    db.session.delete(search)
    db.session.commit()
    flash('Search deleted.', 'success')
    return redirect(url_for('history'))

@app.route('/clear-history', methods=['POST'])
def clear_history():
    Search.query.delete()
    db.session.commit()
    flash('All history cleared.', 'success')
    return redirect(url_for('history'))

if __name__ == '__main__':
    app.run(debug=True)
