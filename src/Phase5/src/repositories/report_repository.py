
from database.connection import get_db_connection


class ReportRepository:

    def get_budget_report(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                Club.Name,
                Budget.AllocatedAmount,
                Budget.RemainingAmount
            FROM Club
            JOIN Budget ON Club.ClubID = Budget.ClubID
        """

        cursor.execute(query)
        report = cursor.fetchall()

        cursor.close()
        conn.close()

        return report

    def get_expense_report(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                Club.Name,
                SUM(Expense.Amount) AS TotalExpenses
            FROM Club
            JOIN Expense ON Club.ClubID = Expense.ClubID
            GROUP BY Club.ClubID, Club.Name
        """

        cursor.execute(query)
        report = cursor.fetchall()

        cursor.close()
        conn.close()

        return report

    def get_event_report(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                ApprovalStatus,
                COUNT(*) AS TotalEvents
            FROM Event
            GROUP BY ApprovalStatus
        """

        cursor.execute(query)
        report = cursor.fetchall()

        cursor.close()
        conn.close()

        return report


report_repository = ReportRepository()
