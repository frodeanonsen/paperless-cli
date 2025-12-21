import datetime as dt
import re

DATE_PREFIX_RE = re.compile(r"^(?P<date>\d{8}|\d{4}-\d{2}-\d{2})\s+(?P<title>.+?)\s*$")
DATE_TITLE_RE = re.compile(r"^(?P<yyyymmdd>\d{8})\s+(?P<title>.*\S)\s*$")


def parse_yyyymmdd(s: str) -> str | None:
    """Parse YYYYMMDD or YYYY-MM-DD string and return ISO date (YYYY-MM-DD) or None."""
    try:
        # Try yyyy-mm-dd format first (has dashes)
        if "-" in s:
            d = dt.datetime.strptime(s, "%Y-%m-%d").date()
        else:
            # Try yyyymmdd format (no dashes)
            d = dt.datetime.strptime(s, "%Y%m%d").date()
        return d.isoformat()
    except ValueError:
        return None


def parse_prefix(filename_stem: str) -> tuple[str | None, str | None]:
    """
    If stem looks like 'YYYYMMDD Title', return (created_iso_date, cleaned_title).
    Else return (None, None).
    """
    m = DATE_PREFIX_RE.match(filename_stem)
    if not m:
        return None, None
    yyyymmdd = m.group("date")
    title = m.group("title").strip()
    iso_date = parse_yyyymmdd(yyyymmdd)
    if not iso_date:
        return None, None
    return iso_date, title


def mtime_iso_datetime(path) -> str:
    """
    Return filesystem modified time as ISO datetime with local timezone offset.
    Paperless upload 'created' accepts datetime strings.
    """
    ts = path.stat().st_mtime
    local_tz = dt.datetime.now().astimezone().tzinfo
    return dt.datetime.fromtimestamp(ts, tz=local_tz).isoformat(timespec="seconds")
