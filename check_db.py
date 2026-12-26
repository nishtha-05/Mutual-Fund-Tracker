import sqlite3
from fetch_data import load_from_db


conn = sqlite3.connect("funds.db")

total = conn.execute("SELECT COUNT(*) FROM nav_history").fetchone()[0]
dates = conn.execute("SELECT COUNT(DISTINCT Date) FROM nav_history").fetchone()[0]
funds = conn.execute("SELECT COUNT(DISTINCT Scheme_code) FROM nav_history").fetchone()[0]

print("Total rows:", f"{total:,}")
print("Different dates:", dates)
print("Different funds:", f"{funds:,}")




# conn = sqlite3.connect("funds.db")
# print(conn.execute("SELECT COUNT(*) FROM nav_history").fetchone())  #how many rows the table holds. .fetchone() returns the single answer.
# print(conn.execute("SELECT * FROM nav_history LIMIT 3").fetchall()) #asks for all columns of the first 3 rows
# conn.close()



# conn = sqlite3.connect("funds.db")
# print(conn.execute("SELECT COUNT(*) FROM nav_history").fetchone())
# print(conn.execute("SELECT MIN(Date), MAX(Date) FROM nav_history WHERE Date >= '2026-08-01'").fetchone())
# print(conn.execute("SELECT COUNT(DISTINCT Date) FROM nav_history WHERE Date >= '2026-08-01'").fetchone())
# conn.close()


print(conn.execute("""
select count(Scheme_code) from nav_history 
where Date = '2026-12-06'""" ).fetchone())



# rows = conn.execute("""
#     SELECT Date, COUNT(*) FROM nav_history
#     WHERE Date >= '2026-08-20'
#     GROUP BY Date ORDER BY Date
# """).fetchall()
# print("Dates from 20 Aug:", len(rows))
# print("Low-count days:", [r for r in rows if r[1] < 5000])
# conn.close()

print(conn.execute("""
    SELECT count(*) FROM nav_history
""").fetchall())
# print(conn.execute("""
#     SELECT Option, COUNT(*) FROM nav_history
#     GROUP BY Option ORDER BY COUNT(*) DESC
# """).fetchall())


conn.close()