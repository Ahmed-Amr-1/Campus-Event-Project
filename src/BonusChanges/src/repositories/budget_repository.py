
from database.connection import get_db_connection


class BudgetRepository:

    def get_all(self):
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

    def allocate(self, club_id, amount):
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO Budget (ClubID, AllocatedAmount, RemainingAmount)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                AllocatedAmount = AllocatedAmount + %s,
                RemainingAmount = RemainingAmount + %s
        """

        cursor.execute(
            query,
            (club_id, amount, amount, amount, amount)
        )

        conn.commit()
        cursor.close()
        conn.close()

    def get_budget_alerts(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                Club.ClubID,
                Club.Name,
                Budget.AllocatedAmount,
                Budget.RemainingAmount,
                (Budget.AllocatedAmount - Budget.RemainingAmount) AS TotalSpent,
                CASE
                    WHEN Budget.RemainingAmount <= 0
                    THEN 'Budget exhausted'
                    ELSE 'Budget warning'
                END AS AlertStatus
            FROM Club
            JOIN Budget ON Club.ClubID = Budget.ClubID
            WHERE Budget.AllocatedAmount > 0
            AND (
                Budget.AllocatedAmount - Budget.RemainingAmount
            ) >= (Budget.AllocatedAmount * 0.80)
        """

        cursor.execute(query)
        alerts = cursor.fetchall()

        cursor.close()
        conn.close()

        return alerts


budget_repository = BudgetRepository()
