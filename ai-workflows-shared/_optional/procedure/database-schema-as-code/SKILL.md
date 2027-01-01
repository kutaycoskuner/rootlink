---
name: database-schema-as-code
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: A database's schema is one file in the repository, compared with the live database and versioned, with migrations for breaking changes. Use when you design, create or change tables, columns, keys or seed lists, write a migration, apply a schema, or the user asks how the database is built.
---

# Database schema as code

- <purpose>
    - the database's structure is described once, in the repository, and brought about by a tool -- never typed by hand on a server
    - running the tool again changes nothing; differences that could lose data are reported, not applied
    - every change has a version, a written path from the old version to the new one, and a picture

## Contract

1. **One desired-state file is the single source.**
    - tables, columns (type, required/optional, unique, default), foreign keys and the rows of fixed lists live in one data file (e.g. `<repo>/db/schema.yaml`)
    - data only; the tool holds the logic (see `separate-data-from-logic`)
    - derived parts are added by the tool, not repeated in the file: primary key column, timestamps, the columns of fixed lists, one index per foreign key, constraint names
    - the diagram and the documentation tables are generated from this file, never drawn or typed separately
2. **The tool compares, then adds -- in one transaction.**
    - reads the live database from its own catalogues (information schema), read-only
    - three result lists
        - to create: missing tables, columns, keys, indexes, triggers, fixed-list rows; in an order that works (tables, then foreign keys, then indexes, rows, triggers)
        - conflicts: another type, required vs. optional, a foreign key pointing elsewhere, a new required column without default in a table that has rows; reported, never changed
        - notes: tables or columns only in the database; kept, listed
    - a dry-run command (`--plan`) prints the lists and changes nothing; the apply command (`--apply`) runs all additions in ONE transaction: all or nothing
    - never drops, renames or alters existing data on its own
    - a matching database gives "nothing to do" (like a configuration tool's check mode)
3. **The schema has a version, recorded in the database.**
    - the file carries `version: MAJOR.MINOR.PATCH`; apply writes each applied version into a tool-owned table (e.g. `meta__schema_versions`: version, time, migrations run, number of actions)
    - the dry run shows both: file version and database version
4. **Every change to the file raises the version, in the same commit.**

    | kind | examples | bump | also needed |
    |---|---|---|---|
    | MAJOR, breaking | rename or drop a column/table, change a type, optional -> required, split/merge tables, move data | X+1.0.0 | a hand-written migration `<migrations>/<new version>.sql` |
    | MINOR, additive | new table, new column that may be empty or has a default, new fixed-list rows | X.Y+1.0 | nothing; apply adds it |
    | PATCH, no structure | comments, display names of list rows, indexes | X.Y.Z+1 | nothing |

    - a one-line entry per version in the file's own history comment
5. **Migrations do what the comparison must not.**
    - one SQL file per version that needs one, named by the version it leads to
    - apply runs every migration above the database's version up to the file's, in version order, each once, before the additions, in the same transaction; then records the new version
    - refused: database newer than the file (old code must not touch a newer database); a major step without a migration for the new major
    - a migration that has run anywhere is never edited; fixes come as the next version
    - write it to fail loudly, no guarding `IF EXISTS` around a step that must happen
6. **Every schema version gets its diagram.**
    - apply (and an explicit draw command) writes one diagram file per schema version, e.g. `<graphs>/_<YYYYMMDD>-database-v<version>.json`; an existing version's diagram is left alone, old ones stay for comparison
    - one box per table with every column, frames per area, one arrow per foreign key; generated from the desired-state file

## Procedure for a change

1. **Edit the desired-state file and raise the version** by the rule above; add the history line.
2. **Breaking change: write the migration first**, then put the new target state into the file.
3. **Dry run against a local copy** (a throwaway database, ideally restored from a backup of the real one); read conflicts and notes.
4. **Back up the real database** before anything breaking.
5. **Apply on the real database**: dry run, apply, dry run again -> "nothing to do", versions equal; the diagram for the new version appears.
6. **Commit** file, migration, generated documentation and tool changes together (the diagram may stay a private draft).

## Design rules for the schema itself

1. **Names follow one convention**, written at the top of the file (e.g. plural snake_case tables, prefixes for fixed lists and detail/junction tables, a double underscore between concepts) and are plain identifiers that never need quoting.
2. **One id type everywhere** (e.g. `bigint` identity); foreign keys `<singular>_id`.
3. **Foreign keys restrict deletes by default**; cascading deletes only on purpose, for pure detail rows.
4. **Fixed lists are tables with a stable code and a display name**, not enum types: a new value is a row, not a schema change.
5. **Files stay on disk**; the database holds path, checksum, size.
6. **Archive instead of delete** for business records, until a deletion rule (e.g. privacy requests) is decided.
7. **Personal data** means encrypted backups and access only over a secure channel (SSH tunnel), never a public database port.

## Checks before calling it done

1. **Tests without a database** pass: the file loads and every foreign key resolves; an empty database gets the full plan in a working order; a matching description gets "nothing to do"; each conflict type is reported and turned into no SQL; version decisions (refusals, migration order).
2. **On a throwaway database:** plan, apply, plan again -> "nothing to do".
3. **On the real database:** the same, versions recorded, the new tables visible in a client connected to the right database (not the server's default one).

## Changelog
- 1.0.0 — first public version
