"""Take only the newest page of a Bina chain's file listing.

The Bina sites (King Store, Good Pharm, Super Sapir, Maayan 2000...) keep weeks
of files. A listing answers with at most 1,000 rows, newest first, and in
December 2026 the library began following a full answer with one query per
branch and then paging back through the whole history. King Store went from its
newest files to more than 10,000, most of them superseded copies that
scripts/dumps.py throws away, and the job hit its 90-minute limit.

One page per file type is already several days of every branch: on 2026-12-31
King Store published 48 PriceFull files a day, Good Pharm 98, Super Sapir 92.
So once a query names a single file type, a full answer is enough.
"""

import multiprocessing

from il_supermarket_scarper.engines.bina import Bina


def newest_page_only():
    """Stop the library narrowing a listing that already names a file type.

    The library scrapes in a child process, which sees this change only if it
    is forked. That is the default on the runners' Python 3.11 but not on a
    Mac or from Python 3.14, so it is asked for by name.
    """
    multiprocessing.set_start_method("fork", force=True)
    narrow = getattr(Bina, "_narrow_query", None)
    if narrow is None:
        # The library is installed from main. Without this method it does not
        # page through history, so there is nothing to stop.
        print("[fetch] the library no longer has Bina._narrow_query - listing as it does")
        return

    async def _narrow_query(self, query, last_day, when_date, store_codes):
        if query["WFileType"] not in ("", 0):
            return []
        return await narrow(self, query, last_day, when_date, store_codes)

    Bina._narrow_query = _narrow_query
