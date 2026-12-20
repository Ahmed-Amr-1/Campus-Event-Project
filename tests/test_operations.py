from io import BytesIO
import pytest
from werkzeug.datastructures import FileStorage
from services.ticket_adapter import TicketAdapter,club_logo
from controllers.operations_controller import safe_cell


def test_ticket_roundtrip():
    adapter = TicketAdapter()
    code = "b2"*24
    png = adapter.make(code)
    assert adapter.scan(FileStorage(BytesIO(png),filename="ticket.png")) == code


def test_reject_bad_image():
    with pytest.raises(ValueError):
        club_logo(FileStorage(BytesIO(b"bad"),filename="fake.png"))


def test_csv_cell():
    assert safe_cell("=1+1") == "'=1+1"
    assert safe_cell(42) == 42


@pytest.mark.parametrize("invalid",["NaN","Infinity","-1.00","2.002"])
def test_reject_invalid_amount(invalid):
    from services.money import money
    with pytest.raises(ValueError):
        money(invalid)
