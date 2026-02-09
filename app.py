from flask import Flask, render_template, request, redirect
import pandas as pd
import os

app = Flask(__name__)

BOOK_FILE = "books.xlsx"
ISSUED_FILE = "issued.xlsx"

if not os.path.exists(BOOK_FILE):
    pd.DataFrame(columns=["BookID","Title","Author","Status"]).to_excel(BOOK_FILE,index=False)

if not os.path.exists(ISSUED_FILE):
    pd.DataFrame(columns=["BookID","Title","StudentName"]).to_excel(ISSUED_FILE,index=False)

@app.route('/')
def login():
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def do_login():
    if request.form['username']=="admin" and request.form['password']=="admin123":
        return redirect('/dashboard')
    return "Login Failed ra 😭"

@app.route('/dashboard')
def dashboard():
    return render_template("dashboard.html")

@app.route('/add', methods=['GET','POST'])
def add():
    if request.method=='POST':
        df=pd.read_excel(BOOK_FILE)
        df.loc[len(df)] = [
            request.form['bookid'],
            request.form['title'],
            request.form['author'],
            "Available"
        ]
        df.to_excel(BOOK_FILE,index=False)
        return redirect('/dashboard')
    return render_template("add_book.html")
@app.route('/search', methods=['GET','POST'])
def search():
    books = []
    if request.method == 'POST':
        key = request.form['key']
        df = pd.read_excel("books.xlsx")
        books = df[df.apply(lambda r: key.lower() in str(r).lower(), axis=1)].to_dict('records')
    return render_template("search.html", books=books)

@app.route('/issue', methods=['GET','POST'])
def issue():
    if request.method=='POST':
        bid=request.form['bookid']
        student=request.form['student']
        df=pd.read_excel(BOOK_FILE)
        issued=pd.read_excel(ISSUED_FILE)
        df.loc[df.BookID==bid,"Status"]="Issued"
        book=df[df.BookID==bid].iloc[0]
        issued.loc[len(issued)] = [bid, book.Title, student]
        df.to_excel(BOOK_FILE,index=False)
        issued.to_excel(ISSUED_FILE,index=False)
        return redirect('/dashboard')
    return render_template("issue.html")

@app.route('/return', methods=['GET','POST'])
def ret():
    if request.method=='POST':
        bid=request.form['bookid']
        df=pd.read_excel(BOOK_FILE)
        issued=pd.read_excel(ISSUED_FILE)
        df.loc[df.BookID==bid,"Status"]="Available"
        issued=issued[issued.BookID!=bid]
        df.to_excel(BOOK_FILE,index=False)
        issued.to_excel(ISSUED_FILE,index=False)
        return redirect('/dashboard')
    return render_template("return.html")

@app.route('/issued')
def issued_books():
    return render_template("issued_books.html",books=pd.read_excel(ISSUED_FILE))

app.run(debug=True)