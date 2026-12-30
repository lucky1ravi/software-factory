# The app for many products

The app was built for a handful of apps and requests, all on one page. These rules hold for
hundreds of products and thousands of requests.

## Rules

- **No page grows without end.** Every list that can grow is searched, sorted and shown in
  pages of 25, 50 or 100.
- **One place for one thing.** A product has its own page. Its requests, fixes, faults,
  modules and releases are there, not spread over the app.
- **Development reads in order.** A product's requests are numbered from its first one, so
  the history can be read as it happened.
- **The first screen is about now**: figures, what needs you, and what is under way.
- **The way back keeps your place**: search, filter, sort and page are remembered.

## Screens

| Screen | Holds |
| --- | --- |
| Today | Figures, what needs you, what is under way, what finished last |
| Products | Every product, one row each |
| A product | Overview, Development, Fixes |
| Requests | Every request, filtered by state, kind and product |
| A request | Overview, Questions or Review, Documents, with what happened beside them |

The menu holds these, then Lessons, Money, Daily report, Alerts, Teams, Agents and AI
providers. It folds to its pictures. `screens.md` says how the pages are made.

## Next, not built

- **An index of runs.** The server searches, sorts and pages all runs, and keeps what it
  has read from GitHub, also between starts on your computer. It still holds every run in
  memory and lists the whole branch on each look. Tens of thousands of runs need an index.
- **Which requests went into each release.** A product's Releases tab lists every release
  from its release runs on GitHub, but not the requests that each one carried.
- **More than one owner** for a product. It has one owner and one team.
