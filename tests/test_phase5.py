import os
import sys
import unittest
from unittest.mock import patch

# Add src/ to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))


from repositories.club_event_repository import ClubEventRepository


class TestEventBudget(unittest.TestCase):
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
