"""Measure the size of the public archive without downloading any data file.

MODE: Drive. The owner writes every line below this docstring. The AI wrote the
docstring only, reviews on request, and does not edit this file.

WHY
    Decisions D4 (keep raw zips?) and D5 (every symbol or top N?) wait on real numbers.
    The "2-6 TB" figure in the original plan was a guess. This script replaces it.

WHAT IT DOES
    Asks the archive's file listing "what is under this folder?", one page at a time,
    and adds up file counts and bytes per symbol. It reads listings only. It never
    downloads a .zip or a .CHECKSUM file.

THE LISTING ENDPOINT (checked by hand on 2026-11-29)
    GET https://s3-ap-northeast-1.amazonaws.com/data.binance.vision
        ?delimiter=/&prefix=<folder path ending in />
    Returns XML. At most 1,000 entries per page.
      <CommonPrefixes><Prefix>  one per sub-folder (only when delimiter=/ is sent)
      <Contents>                one per file: <Key>, <Size> in bytes, <LastModified>
      <IsTruncated>             "true" when there is another page
      <NextMarker>              where the next page starts; send it back as marker=<value>
    Without delimiter=/ you get every file under the prefix, flat, and NO NextMarker:
    the next marker is then the last <Key> on the page. Read the API page below and
    confirm this yourself before relying on it.

CONTRACT
    Input (command line):
        prefix   one folder, for example  data/spot/monthly/trades/
        --out    output folder, default  out/sizing/   (git-ignored)
    Output: one CSV per prefix, one row per symbol, with columns
        prefix, symbol, zip_count, checksum_count, zip_bytes,
        first_key, last_key, newest_last_modified
    plus one printed line at the end: symbols, files, total bytes, requests made.
    Behaviour:
        1. One request at a time. Pause at least 0.2 s between requests.
        2. On HTTP 429 or 5xx: wait, double the wait, retry, give up after 5 tries
           with a clear error. Never loop forever.
        3. Send a User-Agent that names the project and its repository URL.
        4. Resume: if the CSV for a prefix already exists, skip it unless --force.
           Write to a temporary name and rename when the prefix is complete.
        5. No third-party packages. Standard library only.
        6. Any unexpected XML (missing Size, unknown tag at the top) stops the run
           with an error. Do not guess and carry on.

SCOPE: the twelve prefixes to measure
    markets      data/spot/   and   data/futures/um/
    periods      daily/       and   monthly/
    data types   trades/   aggTrades/   klines/   (klines: only the 1m/ sub-folder)
    Klines have one more folder level (<SYMBOL>/1m/). Do not walk the other
    intervals: that is tens of millions of entries we do not need.

SUGGESTED SHAPE (yours to change)
    fetch_page(prefix, marker, delimiter) -> bytes       the only function that
                                                          touches the network
    parse_page(xml_bytes) -> a small record              pure: no network, no clock,
        (files, sub_folders, is_truncated, next_marker)   so it can be unit-tested
                                                          from a saved XML file
    list_symbols(prefix) -> list of sub-folders          pages with delimiter=/
    list_files(symbol_prefix) -> iterator of files       pages without a delimiter
    summarise(files) -> one CSV row
    main()                                               argparse, loop, write CSV

MILESTONES (run the file after each one; commit after each one)
    1. Fetch one page for data/spot/monthly/trades/ and print the raw text.
    2. Parse it: print the root tag (note the {namespace} in front of it), then
       the first five sub-folder names.
    3. Follow pages until IsTruncated is false. Print how many symbols exist.
    4. For ONE symbol, list its files and print count and total bytes.
       Check BTCUSDT monthly trades by hand against about 80 GB.
    5. Loop over all symbols for one prefix and write the CSV.
    6. Add the pause, the retry, and resume. Then run all twelve prefixes.

BEFORE YOU START, WRITE YOUR TEST LIST (plain words, in tests/human/)
    For parse_page: what must it return for a page with files only? Sub-folders
    only? An empty folder? The last page? A page where a tag is missing?

READ FIRST
    S3 ListObjects (v1), response elements and NextMarker:
        https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjects.html
    urllib.request (fetching a URL, setting a header, HTTPError):
        https://docs.python.org/3/library/urllib.request.html
    urllib.parse.urlencode (building the query string safely):
        https://docs.python.org/3/library/urllib.parse.html
    xml.etree.ElementTree (fromstring, findall, "Parsing XML with Namespaces"):
        https://docs.python.org/3/library/xml.etree.elementtree.html
    csv.DictWriter:   https://docs.python.org/3/library/csv.html
    argparse tutorial: https://docs.python.org/3/howto/argparse.html

WHAT THIS SCRIPT DOES NOT DO
    It does not estimate download days or cost. Those are arithmetic on its output
    and are worked out together, in writing, in docs/decisions/D5-scope.md.
"""
