# How OpenHive decides what goes on the map

This is a first draft. It will change as the people who contribute shape it.

## Who does what

| Role | Who | What they can do |
| --- | --- | --- |
| **Contributor** | Anyone, under a username or initials | Add roads, buildings and places to the local layer |
| **Reviewer** | Contributors with experience, agreed by the maintainers | Check other people's additions and mark them reviewed, ready for OpenStreetMap, or rejected |
| **Maintainer** | The project lead, and later others chosen by contributors | Appoint reviewers, settle disputes, keep these rules |
| **Mapper** | Anyone with an OpenStreetMap account who follows its rules | Check prepared additions and upload them to OpenStreetMap by hand |

Nobody reviews their own additions. The checker in `tools/local_layer.py` enforces this.

How to review, step by step, is in [REVIEWING.md](REVIEWING.md).

## Becoming a reviewer

At first, reviewers are people who have had several of their own additions reviewed and accepted, or who already map on OpenStreetMap. A maintainer adds them to a list of reviewers in this repository.

## When people disagree

- **About a name:** keep both. The main name goes in `name`; others people use go in `note` and, if sent to OpenStreetMap, in its `alt_name` tag.
- **About where something is, or whether it exists:** it stays an `estimate` until someone checks it again in person, with a GPS track or photo.
- **Still unresolved:** a maintainer decides, and writes the reason in `review_note`.

## Bad or harmful additions

- Wrong additions are rejected with a reason in `review_note`. Mistakes are normal and nobody is blamed for them.
- Deliberately false additions, copying from closed maps such as Google Maps, or recording private details lead to that contributor's additions being removed, and they lose the ability to contribute.
- Anything that could put people at risk, such as who lives where or a building's security, is removed immediately.

## Changing these rules

Anyone can suggest a change by opening an issue. Changes are agreed in the open, in the issue, before a maintainer updates this page.
