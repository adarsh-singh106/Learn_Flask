from flask import Flask, render_template, redirect, url_for, request, session
from forms  import form

app = Flask(__name__)

app.secret_key = "ash"

@app.route('/', methods=["GET", "POST"])
def home():
    return render_template("home.html")

@app.route('/regester',methods=["GET","POST"])
def regester():
    f = form
    name = f.name


# ❌ Missing leading slash in route — Flask won't match this without '/'
@app.route('/feedback')  
def feedback():
    return render_template("feedback.html")

@app.route('/submit', methods=["GET", "POST"])
def submit_form():
    name = request.form.get("name")
    session["name"] = name
    email = request.form.get("email")
    session["email"] = email
    thoughts = request.form.get("thoughts")
    session["thoughts"] = thoughts
    
    # ❌ Wrong redirect — should use url_for() to avoid hardcoding paths
    return redirect(url_for('thanku'))  

# ❌ Missing leading slash in route — Flask requires it
@app.route('/thanku')  
def thanku():
    return render_template("result.html", name=session["name"], thoughts=session["thoughts"])
    
if __name__ == "__main__":
    app.run(debug=True)
