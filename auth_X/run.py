from app import create_app, db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Creates SQLite tables
    app.run(debug=True, host='0.0.0.0')  # Runs the app on port 5555 with debug mode enabled