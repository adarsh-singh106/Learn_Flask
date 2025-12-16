from flask import Flask, request, render_template, Response, session, redirect, url_for
# FIX: use render_template (not template_rendered). Removed incorrect import.
'''
1. Route Name Must be Unique
2. Every Funtion After Route name Must return somthing
3. Route Name Should Be readable Enough
'''
app = Flask(__name__)
app.secret_key = "change-this-in-production"  # FIX: session requires a secret key

@app.route("/")  # / --> default Home Page
def home():
    return "Hello World!! This is My First Flask Appn."

@app.route("/about")
def about():
    return "My name is ash"

@app.route("/contact")
def contact():
    return "Sorry But Not EveryOne Gets Me"

@app.route("/subs", methods=["GET", "POST"])
def submition():
    if request.method == "POST":
        return "You Are Sending Data"
    else:
        return "You are Just Viewing Data"

@app.route("/add/<int:a>/<int:b>", methods=["GET", "POST"])
def add(a, b):
    if request.method == "POST":
        print("You Are Sending Data")
        return f"{a}+{b}= {a+b}"
    else:
        print("You are Just Viewing Data")
        return f"{a}+{b}= mai nhi batunga"

@app.route('/thankx')  # FIX: use lowercase path (convention). Keep endpoint name 'thankx'.
def thankx():
    if "user" in session:
        return render_template('thankyou.html', username=session["user"])
    return redirect(url_for('home'))  # FIX: render_template (not template_rendered)

@app.route('/login', methods=["GET"])
def login_page():
    # Shows the login form (make sure your inputs use name="username" and name="password")
    return render_template("index.html")

@app.route('/submit', methods=["POST"])  # FIX: only POST for form submission
def submit():
    # FIX: keys must match your HTML <input name="..."> attributes
    username = request.form.get("username")
    pw = request.form.get("password")

    # FIX: form values are strings; compare to string (or cast to int safely)
    if username == "poco" and pw == "9021":
        session["user"] = username
        return redirect(url_for('thankx'))  # FIX: url_for takes endpoint name, no leading slash

    # Simple error responses (you could return proper status codes too)
    if username != "poco":
        return Response("Invalid Username", mimetype="text/plain")
    else:
        return Response("Invalid Password", mimetype="text/plain")
@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect(url_for('home'))

# No need for a trailing redirect here; all branches return above.

if __name__ == "__main__":
    app.run(debug=True)

# To Run the file
# paste in Terminal --> flask run

