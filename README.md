# Web Image Scraper

A lightweight, full-stack web application built with Python and Flask that autonomously scrapes, downloads, and manages media from any user-provided URL. 

## Features
- **Intelligent Scraping:** Uses `BeautifulSoup` to bypass modern lazy-loading (`data-src`, `srcset`) and extract real image URLs.
- **Dynamic File Formatting:** Reads HTTP network headers to automatically detect and assign the correct file extensions (e.g., `.svg`, `.webp`, `.png`) to downloaded media.
- **Optimized Storage:** Stores heavy binary image files directly on the local file system while managing relational metadata and string references via a SQLite database.
- **History Management:** Provides a responsive Bootstrap UI to view, revisit, or delete past searches and their associated images.

## Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite, SQLAlchemy (ORM)
- **Scraping:** BeautifulSoup, Requests
- **Frontend:** HTML, CSS (Bootstrap 5), Jinja2

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/justinr25/image-scraper.git
   cd image-scraper
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install Flask Flask-SQLAlchemy requests beautifulsoup4
   ```

4. **Initialize the database:**
   ```bash
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

5. **Run the application:**
   ```bash
   python app.py
   ```

6. Open your web browser and navigate to `http://127.0.0.1:5000` to start scraping!
