from unittest.mock import patch

import pytest

from dhanhq import DhanContext
from dhanhq.dhanhq import dhanhq


@pytest.fixture
def client():
    return dhanhq(DhanContext("test_client_id", "test_access_token"))


class TestSuperOrderLegNameCase:
    """Leg names are enum-like values: any case the caller writes must work."""

    @pytest.mark.parametrize("leg", ["ENTRY_LEG", "entry_leg", "Entry_Leg"])
    @patch("dhanhq.dhan_http.DhanHTTP.put")
    def test_modify_accepts_any_case(self, mock_put, client, leg):
        client.modify_super_order("ORDER1", "LIMIT", leg, quantity=5, price=100)

        assert mock_put.call_args[0][0] == "/super/orders/ORDER1"
        assert mock_put.call_args[0][1]["legName"] == "ENTRY_LEG"

    @pytest.mark.parametrize("leg", ["TARGET_LEG", "target_leg", "Target_Leg"])
    @patch("dhanhq.dhan_http.DhanHTTP.put")
    def test_modify_target_leg_any_case(self, mock_put, client, leg):
        client.modify_super_order("ORDER1", "LIMIT", leg, targetPrice=110)

        assert mock_put.call_args[0][1]["legName"] == "TARGET_LEG"

    def test_modify_rejects_an_unknown_leg(self, client):
        with pytest.raises(ValueError, match="Invalid leg_name"):
            client.modify_super_order("ORDER1", "LIMIT", "PROFIT_LEG", quantity=5)

    @pytest.mark.parametrize("leg", ["STOP_LOSS_LEG", "stop_loss_leg", "Stop_Loss_Leg"])
    @patch("dhanhq.dhan_http.DhanHTTP.delete")
    def test_cancel_accepts_any_case(self, mock_delete, client, leg):
        client.cancel_super_order("ORDER1", leg)

        mock_delete.assert_called_once_with("/super/orders/ORDER1/STOP_LOSS_LEG")

    def test_cancel_rejects_an_unknown_leg(self, client):
        with pytest.raises(ValueError, match="Invalid order_leg"):
            client.cancel_super_order("ORDER1", "profit_leg")
