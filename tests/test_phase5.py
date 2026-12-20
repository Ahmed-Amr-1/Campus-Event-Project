import os
import sys
import unittest
from unittest.mock import patch

# Add src/ to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from controllers.club_event_controller import check_budget_alert, VALID_EXPENSE_CATEGORIES
from repositories.club_event_repository import ClubEventRepository


class TestPhase5AndBonus(unittest.TestCase):
    # Unit Test 1 (FR14 & Bonus Alert): Normal budget (< 80%)
    def test_budget_alert_normal(self):
        result = check_budget_alert(1000.0, 400.0)
        self.assertEqual(result['remaining'], 600.0)
        self.assertEqual(result['usage_percent'], 40.0)
        self.assertIsNone(result['alert'])

    # Unit Test 2 (Bonus Alert): Warning triggered (>= 80%)
    def test_budget_alert_warning(self):
        result = check_budget_alert(1000.0, 850.0)
        self.assertEqual(result['remaining'], 150.0)
        self.assertIn('WARNING', result['alert'])

    # Unit Test 3 (Bonus Alert): Critical triggered (>= 100%)
    def test_budget_alert_exceeded(self):
        result = check_budget_alert(1000.0, 1100.0)
        self.assertEqual(result['remaining'], -100.0)
        self.assertIn('CRITICAL', result['alert'])

    # Unit Test 4 (Bonus Expense Categories)
    def test_valid_expense_categories(self):
        self.assertIn('Venue', VALID_EXPENSE_CATEGORIES)
        self.assertIn('Catering', VALID_EXPENSE_CATEGORIES)
        self.assertIn('Marketing', VALID_EXPENSE_CATEGORIES)
        self.assertNotIn('InvalidCat', VALID_EXPENSE_CATEGORIES)

    # Unit Test 5 (FR13 Repository): allocate_budget calls DB commit
    @patch('repositories.club_event_repository.get_connection')
    def test_allocate_budget_repository(self, mock_get_conn):
        mock_conn = mock_get_conn.return_value
        mock_cur = mock_conn.cursor.return_value
        mock_cur.rowcount = 1

        updated = ClubEventRepository.allocate_budget(1, 500.0)
        self.assertTrue(updated)
        mock_conn.commit.assert_called_once()


if __name__ == '__main__':
    unittest.main()
