# License & Access Manager (LAM)

## Shortcuts, guidelines:

NN - Not Null
UN - Globally unique
Any field (including FK, Unique) that does not have NN, accepts NULLs
Boolean attributes, unless NN, are really three-way toggle - Yes, No, Unset
If only type is specified - assume name = type (e.g., name)
If a FK field name differs from the referenced table name, the target is written in parentheses.

## Stack

## Types:

A field of token(N) means a string up to N with alpha-numeric or '-', start with alpha, cannot have double-dash.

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
- active - boolean - indicate if entry can be referenced.

## Field Groups:
- state: status
- names: short_name, name, long_name
- details: description, notes
- dates: created, updated, activated, disabled, removed, expiration
- location: country, region

## System Entities

The following tables are only managed by admin users:

### Products
- tag (PK)
- active
- owner (contact)
- state, names, details, dates

### Billing
- tag (PK)
- active
- lic_charge: boolean
- cpu_charge: boolean
- cpu_plan: token(12)

### Access
- key (PK)
- active
- run: RUN, VIEW, NONE
- manage: OWNER, MANAGER, NONE

## Entities

All tables without explicit PK should use the id as PK.
All fields are nullable, unless marked as PK or NN.
References between tables are via FK to PK.

### Account

- id
- tag (UN, NN)
- parent (account)
- state, names, details, dates, location
- renewal_date
- billing

Only one level of parents is allowed. If an account has a parent, it cannot be a parent of another account. If an account does not have a parent, we consider it to be the parent of itself.

### Contacts

- id
- key (UN, NN)
- email (UN, NN)
- primary_user (user)
- account (NN)
- state, names, details, dates

Default value for 'key' should be generated, based on account tag, user name, id, ...

### User

- id
- key (UN, NN)
- account (NN)
- contact (NN)
- state, names, details, dates, location

Default value for 'key' should be generated, based on account, user name, id.

User account and the contact account must be in the same parent account. This should allow a contact in a bank "user1@bank.com" to have 2 (or more) identities in the bank risk department, trading department, treasury, ...

### Pools

Group of assets that are managed together:

- id
- account (NN)
- tag (NN)
- state, names, details, dates
- owner (contact)
- free_usage: boolean
- free_cpu: boolean

Account + tag should be unique.

### Assets
- id
- product (NN)
- account (NN)
- tag (NN)
- pool
- state, names, details, dates
- owner (contact)
- expiration_date
- s1, s2, s3 (token(12)), i1, i2, i3 (integer)
- free_usage: boolean
- free_cpu: boolean

The pool (if set) should match the same account id.
product + account + tag should be unique.

### Asset Permission
- user (NN)
- asset (NN)
- access (NN)
- state, dates

PK: user + asset

### Pool Permission
- user (NN)
- pool (NN)
- access (NN)
- state, dates

PK: user + pool

### Operators

The term "users" refers to business users of the application. Operators are the internal support team. Each operator can have different access to the system.

- tag
- email
- active
- create: NONE/BASIC/ALL
- update: NONE/BASIC/ALL
- approver: NONE/BASIC/ALL
- disable: NONE/BASIC/ALL
- remove: NONE/BASIC/ALL
- admin: boolean


The "update" field indicates which tables the operator can modify via workflow.
The "approver" field indicates which workflow changes the operator can approve.
The "admin" field indicates that the operator has access to non-workflow tables, including operator and billing.

All tables except "account" are considered "BASIC". Applying actions to accounts requires "ALL" permissions.

