# Data Model

## Shortcuts, guidelines:

- NN - Not Null
- UN - Globally unique
- token(n) - token-like string up to n characters, Alpha-numeric or dash. Case insensitive (stored/view as uppercase). Start with Alpha, no double-dash.
- varchar(n) - string up to n characters, printable only
- text(n) - multiple line string up to n characters (markdown)
- Boolean attributes, unless NN, are three-way toggles - Yes, No, Unset

Any field (including FK, Unique) that does not have NN, accepts NULLs


If only type is specified - assume name = type (e.g., name)
If a FK field name differs from the referenced table name, the target is written in parentheses.

## Types:

- id (numeric, short int, auto assigned)
- tag token(12)
- key token(16)
- short_name varchar(16)
- name varchar (32)
- long_name varchar(80) full legal name (80 characters)
- description - multiple line description (markdown)
- notes - multiple line description (markdown)
- status: NEW, ACTIVE, SUSPENDED, DISABLED, REMOVED.
- country - 3 letters country code, will create lookup table later.
- region - token(16) - city, region, county, province or state.
- active - boolean - indicates if entry can be referenced.

## Field Groups:
- state: status
- names: short_name, name, long_name
- details: description, notes
- dates: created, updated, activated, disabled, removed, expiration
- location: country, region


