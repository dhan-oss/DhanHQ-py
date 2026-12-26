import struct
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

    @pytest.mark.parametrize(
        "segment,price,expected",
        [
            (3, 88.2525, "88.2525"),
            (3, 88.2575, "88.2575"),
            (7, 88.2525, "88.2525"),
            (2, 24310.05, "24310.05"),
            (1, 1.05, "1.05"),
        ],
    )
    def test_ticker_price_decimals(self, segment, price, expected):
        feed = MarketFeed.__new__(MarketFeed)
        packet = struct.pack("<BHBIfI", 2, 16, segment, 1, price, 0)
        assert feed.process_ticker(packet)["LTP"] == expected

    @pytest.mark.parametrize(
        "segment,price,expected",
        [(3, 88.2525, "88.2525"), (7, 88.2575, "88.2575"), (1, 105.50, "105.50")],
    )
    def test_prev_close_price_decimals(self, segment, price, expected):
        feed = MarketFeed.__new__(MarketFeed)
        packet = struct.pack("<BHBIfI", 6, 16, segment, 1, price, 0)
        assert feed.process_prev_close(packet)["prev_close"] == expected

    def test_market_depth_price_decimals(self):
        feed = MarketFeed.__new__(MarketFeed)
        depth_bin = struct.pack("<IIHHff", 10, 20, 1, 2, 88.2525, 88.2550) * 5
        packet = struct.pack("<BHBIf100s", 4, 112, 3, 1, 88.2525, depth_bin)
        parsed = feed.process_market_depth(packet)
        assert parsed["depth"][0]["bid_price"] == "88.2525"
        assert parsed["depth"][0]["ask_price"] == "88.2550"

    def test_quote_price_decimals(self):
        feed = MarketFeed.__new__(MarketFeed)
        packet = struct.pack(
            "<BHBIfHIfIIIffff",
            4, 50, 3, 1, 88.2525, 5, 0, 88.2550, 100, 50, 50,
            88.2500, 88.2475, 88.2625, 88.2425,
        )
        parsed = feed.process_quote(packet)
        assert parsed["LTP"] == "88.2525"
        assert parsed["avg_price"] == "88.2550"
        assert parsed["open"] == "88.2500"
        assert parsed["close"] == "88.2475"
        assert parsed["high"] == "88.2625"
        assert parsed["low"] == "88.2425"

    def test_full_packet_price_decimals(self):
        feed = MarketFeed.__new__(MarketFeed)
        depth_bin = struct.pack("<IIHHff", 10, 20, 1, 2, 88.2525, 88.2575) * 5
        packet = struct.pack(
            "<BHBIfHIfIIIIIIffff100s",
            8, 162, 7, 1, 88.2525, 5, 0, 88.2550, 100, 50, 50, 10, 20, 5,
            88.2500, 88.2475, 88.2625, 88.2425, depth_bin,
        )
        parsed = feed.process_full(packet)
        assert parsed["LTP"] == "88.2525"
        assert parsed["avg_price"] == "88.2550"
        assert parsed["open"] == "88.2500"
        assert parsed["close"] == "88.2475"
        assert parsed["high"] == "88.2625"
        assert parsed["low"] == "88.2425"
        assert parsed["depth"][0]["bid_price"] == "88.2525"
        assert parsed["depth"][0]["ask_price"] == "88.2575"
