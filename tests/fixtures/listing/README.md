# Listing-page fixtures

Small XML pages in the shape the archive's file listing returns, for testing
`parse_page` in `src/ledger_core/sizing.py` without the network. They hold file names,
sizes and dates only. They hold no trade data.

| File | Shape | Source |
|---|---|---|
| `folders_truncated.xml` | Sub-folders only, more pages, `NextMarker` present | Cut down by hand from a real page seen on 2026-12-05 |
| `files_last_page.xml` | Files only, last page, no `NextMarker` | Cut down by hand from a real page seen on 2026-12-05 |
| `files_truncated_no_marker.xml` | Files only, more pages, no `NextMarker` | Shape seen on 2026-12-05; keys, sizes, dates and ETags are invented |

Differences from a real page:

- A real page is one long line. These are indented so a person can read them.
- A real truncated page has 1,000 entries. These have three or four, and `MaxKeys` still
  says 1000.
- In `folders_truncated.xml` the `NextMarker` was changed to match the last folder kept.

Pages that are broken on purpose (a missing `Size`, a wrong root tag) are not here yet.
They are added once the owner's test list in `tests/human/` says which cases matter.
