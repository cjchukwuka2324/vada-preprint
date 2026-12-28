# Events stamped exactly at the watermark

Checked 27 December 2026 on every built history still on disk. The studied versions of Iolaus count an event stamped exactly at the watermark as covered; the definition in the paper does not. The question is whether any studied history contains such an event.

Method: read each `store.json`, collect every watermark in it (`through`, `verifiedThrough`), and compare them, to the second, with the time of every review event.

| Histories of | Stores | With a watermark | With an event at the watermark |
|---|---:|---:|---:|
| `chains18` | 12 | 12 | 0 |
| `chains19` | 96 | 66 | 0 |
| `chains20` | 8 | 8 | 0 |
| `chains20s2` | 16 | 16 | 0 |
| `chains21` | 48 | 48 | 0 |
| `chains22` | 128 | 128 | 0 |
| `chains23` | 24 | 24 | 0 |
| `chains24dry` | 32 | 32 | 0 |
| `chains25` | 64 | 64 | 0 |
| **All** | **428** | **398** | **0** |

Not covered: the histories of the boundary study and of the real handover run, which are no longer on disk. The build folders are not in the archive, so an outside reader cannot repeat this check. It can be repeated on histories rebuilt in the replication repository.
