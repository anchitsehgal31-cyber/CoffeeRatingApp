# Coffee Rating Application

A full-stack Flask and SQLite web application where users vote for their favorite coffee. Votes are saved to the database immediately and reflected in the interface without a page refresh.

## Features

- Responsive coffee-themed dashboard
- Coffee cards with images, descriptions, vote counts, and vote buttons
- Flask API with SQLite persistence
- Automatic database creation and first-run seed data
- Instant vote updates with the Fetch API
- Rapid-click protection while each vote is saving
- Friendly loading and error states

## Folder Structure

```text
CoffeeRating/
├── app.py
├── requirements.txt
├── README.md
├── database.db
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run Instructions

```bash
python app.py
```

Then open the local URL printed by Flask. The app starts on `http://127.0.0.1:5000` when available and automatically tries `5001`, `5002`, and so on when a port is already occupied.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Vanilla JavaScript
- Fetch API
