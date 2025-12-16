from app import create_app

# The main entry point for the application.
# This script creates an instance of the Flask app using the factory function
# and runs it. You execute this file to start the web server.

app = create_app()

if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0', port=5000)
