import sqlite3

def create_db():
    con=sqlite3.connect(database=r'ims.db')
    cur=con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS employee(eid INTEGER PRIMARY KEY AUTOINCREMENT,name text,email text,gender text,contact text,address text,salary text)")
    con.commit()
    cur.execute("CREATE TABLE IF NOT EXISTS supplier(invoice INTEGER PRIMARY KEY AUTOINCREMENT,name text, item text, total text, contact text, date text)")
    con.commit()
    cur.execute("CREATE TABLE IF NOT EXISTS product(pid INTEGER PRIMARY KEY AUTOINCREMENT, Supplier text,name text,price text,qty text,status text)")
    con.commit()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customer (
            invoice TEXT PRIMARY KEY,
            name TEXT,
            product TEXT,
            price TEXT,
            amount TEXT,
            contact TEXT,
            date TEXT
        )
    """)
    con.commit()


create_db()