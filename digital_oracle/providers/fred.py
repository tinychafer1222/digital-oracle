from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from digital_oracle.http import UrllibJsonClient

from ._coerce import _coerce_float, _coerce_int
from .base import ProviderParseError, SignalProvider

FRED_BASE_URL = "https://api.stlouisfed.org/fred"


class FredHttpClient(Protocol):
    def get_json(self, url: str, params: dict) -> object: ...


@dataclass(frozen=True)
class FredSeriesQuery:
    series_id: str
    observation_start: str | None = None
    observation_end: str | None = None
    limit: int | None = None
    sort_order: str = "desc"


@dataclass(frozen=True)
class FredObservation:
    date: str
    value: float


@dataclass
class FredSeries:
    series_id: str
    title: str | None
    frequency: str | None
    units: str | None
    observations: tuple[FredObservation, ...]


@dataclass(frozen=True)
class FredSearchQuery:
    search_text: str
    limit: int = 20


@dataclass(frozen=True)
class FredSeriesInfo:
    series_id: str
    title: str
    frequency: str | None
    units: str | None
    observation_start: str | None
    observation_end: str | None
    popularity: int | None


class FredProvider(SignalProvider):
    provider_id = "fred"
    display_name = "FRED (Federal Reserve Economic Data)"
    capabilities = ("economic_series", "series_search")

    def __init__(self, api_key: str, http_client: FredHttpClient | None = None):
        self.api_key = api_key
        self.http_client = http_client or UrllibJsonClient()

    def get_series(self, query: FredSeriesQuery) -> FredSeries:
        params: dict = {
            "series_id": query.series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": query.sort_order,
        }
        if query.observation_start is not None:
            params["observation_start"] = query.observation_start
        if query.observation_end is not None:
            params["observation_end"] = query.observation_end
        if query.limit is not None:
            params["limit"] = query.limit

        url = f"{FRED_BASE_URL}/series/observations"
        payload = self.http_client.get_json(url, params)
        return self._parse_series(query.series_id, payload)

    def search_series(self, query: FredSearchQuery) -> list[FredSeriesInfo]:
        params = {
            "search_text": query.search_text,
            "api_key": self.api_key,
            "file_type": "json",
            "limit": query.limit,
        }
        url = f"{FRED_BASE_URL}/series/search"
        payload = self.http_client.get_json(url, params)
        return self._parse_search(payload)

    def _parse_series(self, series_id: str, payload: object) -> FredSeries:
        if not isinstance(payload, dict):
            raise ProviderParseError(f"FRED series response is not a dict: {type(payload)}")

        raw_obs = payload.get("observations")
        if not isinstance(raw_obs, list):
            raise ProviderParseError("FRED series response missing 'observations' list")

        observations: list[FredObservation] = []
        for item in raw_obs:
            if not isinstance(item, dict):
                continue
            date = item.get("date", "")
            raw_val = item.get("value", "")
            if raw_val == ".":
                continue
            value = _coerce_float(raw_val)
            if value is None:
                continue
            observations.append(FredObservation(date=date, value=value))

        return FredSeries(
            series_id=series_id,
            title=payload.get("seriess", [{}])[0].get("title") if isinstance(payload.get("seriess"), list) and payload.get("seriess") else None,
            frequency=None,
            units=None,
            observations=tuple(observations),
        )

    def _parse_search(self, payload: object) -> list[FredSeriesInfo]:
        if not isinstance(payload, dict):
            raise ProviderParseError(f"FRED search response is not a dict: {type(payload)}")

        raw_series = payload.get("seriess")
        if not isinstance(raw_series, list):
            raise ProviderParseError("FRED search response missing 'seriess' list")

        results: list[FredSeriesInfo] = []
        for item in raw_series:
            if not isinstance(item, dict):
                continue
            results.append(
                FredSeriesInfo(
                    series_id=item.get("id", ""),
                    title=item.get("title", ""),
                    frequency=item.get("frequency") or None,
                    units=item.get("units") or None,
                    observation_start=item.get("observation_start") or None,
                    observation_end=item.get("observation_end") or None,
                    popularity=_coerce_int(item.get("popularity")),
                )
            )
        return results
