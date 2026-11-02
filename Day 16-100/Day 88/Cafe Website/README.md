# Cafe Finder

A small Flask website for browsing cafes with wifi, built as part of Angela Yu's *100 Days of Code* bootcamp (Day 88). It reads its data from an SQLite database and lets you search, filter, add, edit and delete cafes.

![App screenshot](screenshot.png)

## Features

- Cafes shown as Bootstrap cards: photo, location, seats, coffee price and badges for wifi, sockets, calls and toilet
- Filter by wifi, power sockets, calls and toilet (several filters can be combined)
- Search by cafe name
- Add a new cafe with a form, with server-side validation (required fields, map and image URLs must start with `http://` or `https://`)
- Edit and delete cafes (delete asks for confirmation)
- Friendly messages (success and error) when something is saved, rejected or already exists
- A placeholder image is shown when a cafe photo cannot be loaded
- Responsive layout that works on narrow screens

## Built with

- Python 3
- Flask and Flask-SQLAlchemy
- SQLite
- Bootstrap 5.3 and Jinja2 templates

## Getting started

1. Clone the repository and open the project folder:

   ```bash
   git clone https://github.com/antvakianis-glitch/My-python-bootcamp-2026.git
   cd "My-python-bootcamp-2026/Day 16-100/Day 88/Cafe Website"
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate      # Git Bash on Windows
   # .venv\Scripts\activate           # Windows PowerShell / cmd
   # source .venv/bin/activate        # macOS / Linux
   ```

3. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

4. (Optional) Create a `.env` file next to `main.py` with a secret key. The app also runs without it, using a development key:

   ```
   SECRET_KEY=any-long-random-text
   ```

5. Run the app and open http://127.0.0.1:5000

   ```bash
   python main.py
   ```

## Project structure

```
Cafe Website/
├── main.py               # routes, model and form helpers
├── instance/cafes.db     # SQLite database
├── static/
│   └── placeholder.svg   # shown when a cafe photo fails to load
├── templates/
│   ├── base.html         # layout, navbar and flash messages
│   ├── index.html        # list of cafes, filters and search
│   └── add_cafe.html     # form used for both adding and editing
├── requirements.txt
└── .env.example
```

## About the data

The starting database comes from the course exercise. The cafes are in London, and the information (prices, wifi, photos) was not checked by me and may be out of date. This is a learning project, not a real guide.

## Ideas for the future

- Cafe details page
- Sorting (for example by price)
- Show "unknown" instead of "no" when a detail is missing
- Photo upload instead of image links

## Credits

Project idea and starting data from [100 Days of Code: The Complete Python Pro Bootcamp](https://www.udemy.com/course/100-days-of-code/) by Dr. Angela Yu.