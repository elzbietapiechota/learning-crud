# travel.py

import sqlite3
from sqlite3 import Error

def create_connection(db_file):
   """ create a database connection to the SQLite database
       specified by db_file
   :param db_file: database file
   :return: Connection object or None
   """
   conn = None
   try:
       conn = sqlite3.connect(db_file)
       return conn
   except Error as e:
       print(e)

   return conn

def execute_sql(conn, sql):
   """ Execute sql
   :param conn: Connection object
   :param sql: a SQL script
   :return:
   """
   try:
       c = conn.cursor()
       c.execute(sql)
   except Error as e:
       print(e)

def add_journey(conn, journey):
   """
   Create a new journey into the journeys table
   :param conn: 
   :param journey:
   :return: journey id
   """
   sql = '''INSERT INTO journeys(train_number, route, start_date)
             VALUES(?,?,?)'''
   cur = conn.cursor()
   cur.execute(sql, journey)
   conn.commit()
   return cur.lastrowid

def add_passenger(conn, passenger):
   """
   Create a new passenger into the passengers table
   :param conn:
   :param passenger:
   :return: passenger id
   """
   sql = '''INSERT INTO passengers(journey_id, first_name, last_name, age)
             VALUES(?,?,?,?)'''
   cur = conn.cursor()
   cur.execute(sql, passenger)
   conn.commit()
   return cur.lastrowid

def select_passengers_by_journey(conn, journey_id):
   """
   Query passengers by journey
   :param conn: the Connection object
   :param journy_id:
   :return:
   """
   cur = conn.cursor()
   cur.execute("SELECT * FROM passengers WHERE journey_id=?", (journey_id,))
   rows = cur.fetchall()
   
   return rows

def select_all(conn, table):
    """
    Query all rows in the table
    :param conn: the connection object
    :return:
    """
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table}")
    rows = cur.fetchall()

    return rows

def select_where(conn, table, **query):
    """
    Query rows from table with data from **query dict
    :param conn: the connection object
    "param table: table name
    "param query: dict of attributes and values
    :return:
    """
    
    qs = []
    values = ()
    for k, v in query.items():
        qs.append(f"{k}=?")
        values += (v,)
    q = " AND ".join(qs)
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table} WHERE {q}", values)  
    rows = cur.fetchall()

    return rows    

def update(conn, table, id, **kwargs):
    """    
    update rows of the tabel
    :param conn: the connection object
    :param tabel: table name
    :param id: row id
    :return:
    """
    parameters = [f"{k} = ?" for k in kwargs]
    parameters = ",".join(parameters)
    values = tuple(v for v in kwargs.values())
    values += (id, )

    sql = f'''UPDATE {table}
              SET {parameters}
              WHERE id = ?'''
    
    try:
        cur = conn.cursor()
        cur.execute(sql, values)
        conn.commit()
        print("OK")
    except sqlite3.OperationalError as e:
        print(e)

def delete_where(conn, table, **kwargs):
    """
    Delete rows from table with data from **kwargs dict
    :param conn: the connection object
    "param table: table name
    "param query: dict of attributes and values
    :return:
    """
    
    qs = []
    values = ()
    for k, v in kwargs.items():
        qs.append(f"{k}=?")
        values += (v,)
    q = " AND ".join(qs)
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {table} WHERE {q}", values)
    conn.commit()  
    print("Deleted from the table")

def delete_all(conn, table):
    """delete all rows from the tabel
    :param conn: the connection object
    :param table: table name
    :return:
    """
    cur = conn.cursor()
    cur.execute(f'DELETE FROM {table}')
    conn.commit()
    print("Deleted the table")


if __name__ == "__main__":

    db_file = "ex_travel.db"
    conn = create_connection(db_file)
    if conn is not None:

        # Tworzenie tabel

        create_journeys_sql = """
        -- journeys table
        CREATE TABLE IF NOT EXISTS journeys (
            id integer PRIMARY KEY,
            train_number text NOT NULL,
            route text,
            start_date text
        );
        """
        create_passengers_sql = """
        -- passengers table
        CREATE TABLE IF NOT EXISTS passengers (
            id integer PRIMARY KEY,
            journey_id integer NOT NULL,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            age integer,
            FOREIGN KEY (journey_id) REFERENCES journeys (id)
        );
        """    
        execute_sql(conn, create_journeys_sql)
        execute_sql(conn, create_passengers_sql)

        # Dodawanie wierszy

        journey = [
            ("DBE123", "Warszawa-Olsztyn", "2026-02-22 18:50:00"),
            ("DCE124", "Warszawa-Działdowo", "2026-02-22 17:50:00"),
            ("DDE125", "Olsztyn-Działdowo", "2026-02-22 16:50:00"),
            ("DEE126", "Olsztyn-Kraków", "2026-02-20 15:50:00"),
        ]

        journeys_ids_list = []
        for j in journey:
            journey_id = add_journey(conn, j)
           
            journeys_ids_list.append(journey_id)

        passenger = [
            (journeys_ids_list[0], "Anna", "Nowak", 40),
            (journeys_ids_list[0], "Ewa", "Brak", 50),
            (journeys_ids_list[1], "Tomasz", "Ignaczak", 30),
            (journeys_ids_list[2], "Jan", "Kowalski", 20),
            (journeys_ids_list[2], "Mateusz", "Matczak", 20),
        ]
        for p in passenger:
            passenger_id = add_passenger(conn, p)

        # Aktualizacja danych 

        update(conn, "journeys", 2, train_number="DBE123")
        
        # Dodanie wiersza

        j = ("DEF321", "Poznań-Olsztyn", "2026-02-20 15:50:00")
        add_journey(conn, j)

        # Usuwanie wiersza

        delete_where(conn, "journeys", route="Olsztyn-Kraków")

        # Usuwanie tabeli

        delete_all(conn, "passengers")

    conn.close()