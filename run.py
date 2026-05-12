from app import create_app

# Create the application using the factory function
app = create_app()

if __name__ == '__main__':
    # debug=True allows the server to auto-reload when you change code
    # It also gives you detailed error messages in the browser
    app.run(debug=True)