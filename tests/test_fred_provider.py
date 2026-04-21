from __future__ import annotations

import unittest

from digital_oracle.providers.fred import (
    FredObservation,
    FredProvider,
    FredSearchQuery,
    FredSeries,
    FredSeriesInfo,
    FredSeriesQuery,
)

SAMPLE_OBSERVATIONS_JSON = {
    "observations": [
        {"date": "2026-04-10", "value": "19.23"},
        {"date": "2026-04-09", "value": "21.05"},
        {"date": "2026-04-08", "value": "."},
    ]
}

SAMPLE_SEARCH_JSON = {
    "seriess": [
        {
            "id": "VIXCLS",
            "title": "CBOE Volatility Index: VIX",
            "frequency": "Daily",
            "units": "Index",
            "observation_start": "1990-01-02",
            "observation_end": "2026-04-10",
            "popularity": 95,
        }
    ]
}

EMPTY_OBSERVATIONS_JSON = {"observations": []}
EMPTY_SEARCH_JSON = {"seriess": []}


class FakeHttpClient:
    def __init__(self, response: object):
        self.response = response
        self.last_url: str = ""
        self.last_params: dict = {}

    def get_json(self, url: str, params: dict) -> object:
        self.last_url = url
        self.last_params = dict(params)
        return self.response


class FredProviderTests(unittest.TestCase):
    def _make(self, response: object) -> tuple[FredProvider, FakeHttpClient]:
        client = FakeHttpClient(response)
        return FredProvider(api_key="test_key_123", http_client=client), client

    def test_get_series_parses_observations(self):
        provider, _ = self._make(SAMPLE_OBSERVATIONS_JSON)
        result = provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        self.assertIsInstance(result, FredSeries)
        self.assertEqual(result.series_id, "VIXCLS")
        self.assertEqual(len(result.observations), 2)
        self.assertEqual(result.observations[0].date, "2026-04-10")
        self.assertAlmostEqual(result.observations[0].value, 19.23)
        self.assertEqual(result.observations[1].date, "2026-04-09")
        self.assertAlmostEqual(result.observations[1].value, 21.05)

    def test_missing_value_dot_is_skipped(self):
        provider, _ = self._make(SAMPLE_OBSERVATIONS_JSON)
        result = provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        dates = [o.date for o in result.observations]
        self.assertNotIn("2026-04-08", dates)

    def test_empty_observations_returns_empty_tuple(self):
        provider, _ = self._make(EMPTY_OBSERVATIONS_JSON)
        result = provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        self.assertEqual(result.observations, ())

    def test_api_key_passed_in_request_params(self):
        provider, client = self._make(SAMPLE_OBSERVATIONS_JSON)
        provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        self.assertEqual(client.last_params["api_key"], "test_key_123")

    def test_limit_and_sort_order_params_passed(self):
        provider, client = self._make(SAMPLE_OBSERVATIONS_JSON)
        provider.get_series(FredSeriesQuery(series_id="VIXCLS", limit=30, sort_order="asc"))
        self.assertEqual(client.last_params["limit"], 30)
        self.assertEqual(client.last_params["sort_order"], "asc")

    def test_optional_date_params_not_sent_when_none(self):
        provider, client = self._make(SAMPLE_OBSERVATIONS_JSON)
        provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        self.assertNotIn("observation_start", client.last_params)
        self.assertNotIn("observation_end", client.last_params)

    def test_optional_date_params_sent_when_provided(self):
        provider, client = self._make(SAMPLE_OBSERVATIONS_JSON)
        provider.get_series(
            FredSeriesQuery(
                series_id="VIXCLS",
                observation_start="2025-01-01",
                observation_end="2026-04-10",
            )
        )
        self.assertEqual(client.last_params["observation_start"], "2025-01-01")
        self.assertEqual(client.last_params["observation_end"], "2026-04-10")

    def test_search_series_parses_results(self):
        provider, _ = self._make(SAMPLE_SEARCH_JSON)
        results = provider.search_series(FredSearchQuery(search_text="VIX"))
        self.assertEqual(len(results), 1)
        info = results[0]
        self.assertIsInstance(info, FredSeriesInfo)
        self.assertEqual(info.series_id, "VIXCLS")
        self.assertEqual(info.title, "CBOE Volatility Index: VIX")
        self.assertEqual(info.frequency, "Daily")
        self.assertEqual(info.units, "Index")
        self.assertEqual(info.observation_start, "1990-01-02")
        self.assertEqual(info.observation_end, "2026-04-10")
        self.assertEqual(info.popularity, 95)

    def test_search_series_empty(self):
        provider, _ = self._make(EMPTY_SEARCH_JSON)
        results = provider.search_series(FredSearchQuery(search_text="nothing"))
        self.assertEqual(results, [])

    def test_search_api_key_passed(self):
        provider, client = self._make(SAMPLE_SEARCH_JSON)
        provider.search_series(FredSearchQuery(search_text="VIX"))
        self.assertEqual(client.last_params["api_key"], "test_key_123")

    def test_observations_are_tuple(self):
        provider, _ = self._make(SAMPLE_OBSERVATIONS_JSON)
        result = provider.get_series(FredSeriesQuery(series_id="VIXCLS"))
        self.assertIsInstance(result.observations, tuple)

    def test_series_id_in_result(self):
        provider, _ = self._make(SAMPLE_OBSERVATIONS_JSON)
        result = provider.get_series(FredSeriesQuery(series_id="BAMLH0A0HYM2"))
        self.assertEqual(result.series_id, "BAMLH0A0HYM2")


if __name__ == "__main__":
    unittest.main()
