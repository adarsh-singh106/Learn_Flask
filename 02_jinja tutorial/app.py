from flask import Flask, render_template, redirect, session, url_for, request

app = Flask(__name__)

app.secret_key = "ash"

@app.route('/', methods=["GET"])
def home():
    return render_template("index.html")


@app.route('/submit', methods=['POST'])
def info():
    # ❌ You did not convert inputs to int — all form data comes as strings.
    #    If you don't convert, "90" + "80" would give "9080" (string concat).
    name = request.form.get("student")
    math = int(request.form.get("math"))
    science = int(request.form.get("science"))
    english = int(request.form.get("english"))

    # ❌ Your original average formula would never pass 250 
    #    because average of three subjects (0–100 each) is max 100.
    # ✅ Better: check total marks instead.
    total = math + science + english

    # ✅ Corrected logic for topper levels
    if total > 250:
        is_topper = "max"
    elif total > 150:
        is_topper = "mid"
    else:
        is_topper = "min"

    # ❌ You stored session[name] = {name:[...]} — overcomplicated.
    # ✅ Store each value directly in session for easier use in templates.
    session["name"] = name
    session["math"] = math
    session["science"] = science
    session["english"] = english
    session["is_topper"] = is_topper

    # ❌ You used redirect('result') — that doesn’t build a correct URL automatically.
    # ✅ Use url_for to avoid hardcoding paths.
    return redirect(url_for('result'))


@app.route('/result')
def result():
    # ❌ You originally didn't pass data to result.html, 
    #    so template variables like {{ name }} were empty.
    # ✅ Pass data from session to the template.
    return render_template(
        "result.html",
        name=session["name"],
        math=session["math"],
        science=session["science"],
        english=session["english"],
        is_topper=session["is_topper"]
    )


if __name__ == "__main__":
    # ✅ Debug mode is fine for development only — not in production.
    app.run(debug=True)
