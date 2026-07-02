"""
Shared HTTP fetch helper.

All data_sources/* modules route requests through here so that timeouts,
headers, and error handling stay consistent across ~10 different free
public APIs, each with different reliability characteristics.
"""
import requests

DEFAULT_TIMEOUT = 12
USER_AGENT = "world-monitor-oss/1.0 (+https://github.com/; OSINT dashboard, contact via repo)"


def safe_get(url, params=None, headers=None, timeout=DEFAULT_TIMEOUT):
    """
    GET a URL and return (response_or_none, error_message_or_none).
    Never raises — callers can render a soft "source unavailable" state
    instead of crashing the whole dashboard when one of ~10 upstream
    APIs is down or rate-limiting us.
    """
    hdrs = {"User-Agent": USER_AGENT}
    if headers:
        hdrs.update(headers)
    try:
        resp = requests.get(url, params=params, headers=hdrs, timeout=timeout)
        resp.raise_for_status()
        return resp, None
    except requests.exceptions.Timeout:
        return None, "timed out"
    except requests.exceptions.HTTPError as e:
        return None, f"HTTP {e.response.status_code if e.response is not None else '??'}"
    except requests.exceptions.RequestException as e:
        return None, str(e)
