from fastmcp import FastMCP
import json
import os
import sqlite3
import tempfile
from contextlib import closing

import aiosqlite

# Warning: the temp folder can be wiped on restart or redeploy.
DB_PATH = os.environ.get("DB_PATH", os.path.join(tempfile.gettempdir(), "expenses.db"))
CATEGORIES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "categories.json")

mcp = FastMCP("ExpenseTracker")


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as c, c:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)


init_db()


async def fetch_all(query, params):
    async with aiosqlite.connect(DB_PATH) as c:
        c.row_factory = aiosqlite.Row
        cur = await c.execute(query, params)
        return [dict(r) for r in await cur.fetchall()]


@mcp.tool()
async def add_expense(date: str, amount: float, category: str,
                      subcategory: str = "", note: str = ""):
    '''Add a new expense entry. Date format: YYYY-MM-DD.'''
    if amount <= 0:
        return {"status": "error", "message": "amount must be greater than 0"}
    try:
        async with aiosqlite.connect(DB_PATH) as c:
            cur = await c.execute(
                "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
                (date, amount, category, subcategory, note),
            )
            await c.commit()
            return {"status": "success", "id": cur.lastrowid}
    except Exception as e:
        return {"status": "error", "message": f"Database error: {e}"}


@mcp.tool()
async def list_expenses(start_date: str, end_date: str):
    '''List expense entries within an inclusive date range.'''
    return await fetch_all(
        "SELECT id, date, amount, category, subcategory, note FROM expenses "
        "WHERE date BETWEEN ? AND ? ORDER BY date DESC, id DESC",
        (start_date, end_date),
    )


@mcp.tool()
async def summarize(start_date: str, end_date: str, category: str | None = None):
    '''Summarize expenses by category within an inclusive date range.'''
    query = ("SELECT category, SUM(amount) AS total_amount, COUNT(*) AS count "
             "FROM expenses WHERE date BETWEEN ? AND ?")
    params = [start_date, end_date]
    if category:
        query += " AND category = ?"
        params.append(category)
    query += " GROUP BY category ORDER BY total_amount DESC"
    return await fetch_all(query, params)


@mcp.resource("expense:///categories", mime_type="application/json")
def categories():
    try:
        with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return json.dumps({"categories": [
            "Food & Dining", "Transportation", "Shopping", "Entertainment",
            "Bills & Utilities", "Healthcare", "Travel", "Education",
            "Business", "Other",
        ]}, indent=2)


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)