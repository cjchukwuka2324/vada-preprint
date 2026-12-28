# Live GitHub synchronization test (2026-12-15)

**Run:** `node vada/livesync.mjs [private repository] main 35 10`, once, 19:58:45 to 19:59:35 UTC, against a private repository the author created for the test. Output: `livesync-2026-12-15T19-58-45-606Z.json`. This was the first and only run.

**Setup change before the run.** The session's code-host proxy refuses ref and contents writes through the API, so the branch and fixture file were pushed with git first, and the script was given `LIVESYNC_BRANCH`. The tests themselves (reads, reviews, edits) are unchanged. The proxy also refused to delete the branch afterwards; `vada-sync-20261215T195830Z` remains in the test repository and can be deleted by hand. The draft PR (#1) was closed.

| Test | What it checks | Result |
|---|---|---|
| T1 | A paginated read (page size 10) of 35 COMMENT reviews returns every review submitted before the read began, and classifies as verified-complete | 35/35 in 4 pages; verified-complete; pass |
| T2 | A read stopped after 2 pages is not classified as verified | 20 read; coverage "unavailable"; pass |
| T3 | 5 reviews posted between pages of a read; nothing submitted before the read began is missed | 0 missing; 5 of 5 concurrent reviews seen; pass |
| T4 | An edited review body is detected as a ledger conflict, and re-ingested unchanged reviews are deduplicated | 1 conflict; 39 duplicates rejected; pass |
| T5 | A page past the end is empty | 0 rows; pass |

Clock skew between the host's timestamps and the local clock: about 1 second.

**What this does not test.** Tokens with limited read permission; deleted or hidden records (GitHub does not let a submitted review be deleted); rate limiting; large review counts; other code hosts. It is one run on one repository with the owner's token. A1 is supported for these cases only.
