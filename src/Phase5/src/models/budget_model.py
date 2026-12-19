
from database.connection import get_db_connection


def get_all_budgets():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT 
            Club.ClubID,
            Club.Name,
            Budget.BudgetID,
            Budget.AllocatedAmount,
            Budget.RemainingAmount
        FROM Club
        LEFT JOIN Budget ON Club.ClubID = Budget.ClubID
    """

    cursor.execute(query)
    budgets = cursor.fetchall()

    cursor.close()
    conn.close()

    return budgets


def allocate_budget(club_id, amount):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO Budget (ClubID, AllocatedAmount, RemainingAmount)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
        AllocatedAmount = %s,
        RemainingAmount = RemainingAmount + %s
    """

    cursor.execute(
        query,
        (club_id, amount, amount, amount, amount)
    )

    conn.commit()

    cursor.close()
    conn.close()
