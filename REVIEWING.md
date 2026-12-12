# How to review an addition

Every addition to the local layer needs a second person to check it before it can go anywhere near OpenStreetMap. You don't need any technical skills to review: you need to know the place, and to look at the evidence honestly.

## 1. Find what needs reviewing

Open the area's additions file on GitHub, for example
[`data/libonda-road/libonda-road-additions.geojson`](data/libonda-road/libonda-road-additions.geojson).
GitHub shows it on a map: click a point or line to see its details. Anything with `"review_status": "unreviewed"` is waiting.

## 2. Check it

Ask yourself:

- [ ] **Is it real?** Have you seen it yourself, or does the photo clearly show it?
- [ ] **Is it in the right place?** Within about 10–20 metres, on the right road.
- [ ] **Is it the right kind?** A hump (long, rounded) is not a bump (short, sharp).
- [ ] **Is the name right?** Spelled as on the sign, or as people actually say it.
- [ ] **Is it honest about how sure it is?** Something placed from memory should be an `estimate`, not `verified`.
- [ ] **Is anything private in it?** Nothing about who lives where, no faces, no security features.

You can't review your own additions.

## 3. Give your decision

Open an issue on GitHub (**Issues → New issue**) titled `Review: <what it is>`, for example `Review: speed hump on Libonda Road`, and say one of:

- **Approve:** it's right as it is.
- **Approve with a change:** e.g. "it's a bump, not a hump" or "it's about 30 m further east".
- **Reject:** say why, e.g. "this hump was removed last month".

If you're not on GitHub, tell a maintainer directly; they'll write it in an issue for you, in your words.

## 4. The record is updated

A maintainer copies your decision into the addition, with your name or initials and the date:

```json
"review_status": "reviewed",
"reviewed_by": "your-initials",
"review_date": "2026-12-14"
```

`reviewed` means the addition is right. A verified addition can then be marked `ready_for_osm` so `tools/prepare_osm.py` includes it for a mapper. A rejection gets `"review_status": "rejected"` and your reason in `review_note`.

The issue stays as a public record of who reviewed what and why. The checker refuses any review recorded without a reviewer and date, or by the person who added it.
