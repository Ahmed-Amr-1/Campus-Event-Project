
from database.connection import get_db_connection


def get_all_expenses():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            Expense.ExpenseID,
            Expense.Amount,
            Expense.Date,
            Expense.Description,
            Expense.ClubID,
            Club.Name
        FROM Expense
        JOIN Club ON Expense.ClubID = Club.ClubID
        ORDER BY Expense.Date DESC
    """

    cursor.execute(query)
    expenses = cursor.fetchall()

    cursor.close()
    conn.close()

    return expenses


def add_expense(club_id, amount, date, description):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO Expense (ClubID, Amount, Date, Description)
        VALUES (%s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (club_id, amount, date, description)
    )

    cursor.execute(
        """
        UPDATE Budget
        SET RemainingAmount = RemainingAmount - %s
        WHERE ClubID = %s
        """,
        (amount, club_id)
    )

    conn.commit()

    cursor.close()
    conn.close()