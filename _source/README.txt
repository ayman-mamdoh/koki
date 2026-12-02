Rebuild the homepage: from the repo root run  python3 _source/build.py  (writes out/index.html; copy it to index.html).
Source layout: _source/index.original.html is the page before the Dec 2026 redesign; build.py reorders it and adds the new sections.
News is separate: news/news.json + news/photos/ (updated weekly, do not touch index.html for that).
