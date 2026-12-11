#!/usr/bin/env python3
"""Hourly monitor for Kyiv seasonal fairs using only the official GIS API."""
from __future__ import annotations

import hashlib
import html
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from build_feed_fair import BASE_URL, FIELDS, KYIV, MAPPING_PATH, OUTPUT_PATH, address_match_score, get_segments, normalize

API_LAYER = 1
REPORT_PATH = Path("outpoot/fairs-report.html")
STATE_PATH = Path("outpoot/fairs-monitor-state.json")
API_JSON_PATH = Path("outpoot/fairs-api.json")
WEEKDAYS = ("понеділок", "вівторок", "середа", "четвер", "п’ятниця", "субота", "неділя")
REPORT_URL = "https://sapozhnikua.github.io/yarmarok-kyiv/fairs-report.html"


def fetch_api_rows() -> list[dict]:
    params = urllib.parse.urlencode({
        "where": "1=1",
        "outFields": FIELDS,
        "returnGeometry": "false",
        "orderByFields": "date_release ASC",
        "resultRecordCount": "10000",
        "f": "json",
    })
    url = f"{BASE_URL}/{API_LAYER}/query?{params}"
    request = urllib.request.Request(url, headers={
        "User-Agent": "OSBB-D2A-yarmarok-kyiv/1.0",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(request, timeout=40) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if "error" in payload:
        raise RuntimeError(f"GIS API error: {payload['error']}")
    rows = []
