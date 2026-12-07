# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.


## Backend API

Run from the repository root:

```bash
python -m jobfeed.api
```

The API listens on port `8000`:

```bash
curl "http://localhost:8000/jobs?city=Pune&q=analyst"
```

Results are JSON, fresher-only by default, and sorted by `posted_on` newest first.
Pass `fresher_only=false` to include all experience levels.
