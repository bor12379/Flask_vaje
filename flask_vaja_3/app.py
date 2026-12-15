from flask import Flask, render_template, request
import random as r

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/calc", methods = ["POST"])
def calc():
    print(request.form)
    v1= float(request.form["vnos1"])
    v2= float(request.form["vnos2"])
    rezultat = v1 * v2

    return render_template("index.html",vnos1 = v1,vnos2 = v2, rez = rezultat) 

app.run(debug=True)