"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Return a consistently cased city name, applying known aliases."""
    if not isinstance(city, str):
        return city
    c = " ".join(city.strip().split())
    if not c:
        return c
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common analytics parameters while retaining meaningful query data."""
    if not isinstance(url, str) or not url.strip():
        return ""
    parts = urlsplit(url.strip())
    tracking = {"fbclid", "gclid", "dclid", "mc_cid", "mc_eid"}
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.casefold().startswith("utm_") and key.casefold() not in tracking
    ]
    query.sort()
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path, urlencode(query), ""))


def dedupe(jobs):
    """Remove duplicate posts using case-insensitive fields and clean URLs."""
    seen, out = set(), []
    for j in jobs:
        key = (
            str(j.get("company", "")).strip().casefold(),
            str(j.get("title", "")).strip().casefold(),
            str(normalize_city(j.get("city", ""))).strip().casefold(),
            _canonical_url(j.get("url", "")),
        )
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j.get("city")))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title substring, newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)
    ]

    if city and str(city).strip():
        wanted_city = str(normalize_city(city)).casefold()
        results = [j for j in results if str(j.get("city", "")).casefold() == wanted_city]

    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().casefold()
        results = [j for j in results if needle in str(j.get("title", "")).casefold()]

    return sorted(results, key=lambda j: str(j.get("posted_on", "")), reverse=True)
