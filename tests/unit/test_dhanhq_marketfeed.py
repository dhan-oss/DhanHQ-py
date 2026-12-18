from unittest.mock import MagicMock, patch
import pytest
from dhanhq import MarketFeed, DhanContext

class TestMarketFeed:
    @pytest.fixture
    def mock_context(self):
        return DhanContext("client_id", "access_token")

    @patch("dhanhq.marketfeed.websockets.connect")
    def test_market_feed_init_v2(self, mock_ws_connect, mock_context):
        instruments = [(1, "1333", 15)]
        feed = MarketFeed(mock_context, instruments, version="v2")
        assert feed.client_id == "client_id"
        assert feed.access_token == "access_token"
        assert feed.version == "v2"

    @patch("dhanhq.marketfeed.websockets.connect")
    def test_subscribe_symbols(self, mock_ws_connect, mock_context):
        instruments = [(1, "1333", 15)]
        feed = MarketFeed(mock_context, instruments)
        # Manually attach mock ws since 'run_forever' isn't called to spawn it
        feed.ws = MagicMock()
        
        new_instruments = [(1, "14436", 15)]
        feed.subscribe_symbols(new_instruments)
        # Verify it tries to send subscription packet (implementation detail dependent)
        # For now, just ensuring method runs without error
        assert True

    @patch("dhanhq.marketfeed.websockets.connect")
    def test_subscribe_symbols_with_default_mode_keeps_instruments_reconnectable(self, mock_ws_connect, mock_context):
        feed = MarketFeed(mock_context, [(1, "1333", MarketFeed.Quote)], version="v2")

        # (exchange_segment, security_id) without a mode subscribes in Ticker mode
        feed.subscribe_symbols([(1, "14436")])

        assert sorted(feed.instruments) == [(1, "1333", MarketFeed.Quote), (1, "14436", MarketFeed.Ticker)]
        # The stored list is what gets resubscribed on reconnect, so it must stay valid
        batches = feed.validate_and_process_tuples(feed.instruments)
        assert batches[str(MarketFeed.Ticker)] == [[(1, "14436")]]
        assert batches[str(MarketFeed.Quote)] == [[(1, "1333")]]

    @patch("dhanhq.marketfeed.websockets.connect")
    def test_unsubscribe_symbols_removes_instrument_subscribed_with_default_mode(self, mock_ws_connect, mock_context):
        feed = MarketFeed(mock_context, [(1, "1333"), (1, "11915")], version="v2")

        feed.unsubscribe_symbols([(1, "1333", MarketFeed.Ticker)])

        # Otherwise the instrument would be subscribed again on the next reconnect
        assert feed.instruments == [(1, "11915", MarketFeed.Ticker)]
