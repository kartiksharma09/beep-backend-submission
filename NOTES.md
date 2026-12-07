1. `min_years` selected the last number in experience ranges; it now selects the first (minimum).
2. City aliases and comparisons were case-sensitive; normalization now handles case and whitespace.
3. Duplicate detection did not normalize text or tracking parameters.
4. Duplicate keys now normalize company, title, city, and strip common analytics URL parameters.
5. Added `search()` with city/title filters, optional fresher-only filtering, and newest-first ordering.
6. Added a dependency-free HTTP API at `GET /jobs` (run with `python -m jobfeed.api`).
7. `city` and `q` query parameters map to the requested search filters.
8. `fresher_only=false` allows searching all posts; it defaults to true.
9. Kept the supplied tests unchanged and retained the existing function names.
10. No framework or extra runtime dependency was added.
