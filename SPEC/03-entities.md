# Entities

All tables without explicit PK should use the id as PK.
All fields are nullable, unless marked as PK or NN.
References between tables are via FK to PK.

## Account

- id
- tag (UN, NN)
- parent (account)
- state, names, details, dates, location
- renewal_date
- billing

Only one level of parents is allowed. If an account has a parent, it cannot be a parent of another account. If an account does not have a parent, we consider it to be the parent of itself.

## Contact

- id
- key (UN, NN)
- email (UN, NN)
- primary_user (user)
- account (NN)
- state, names, details, dates

Default value for 'key' should be generated, based on account tag, user name, id, ...

## User

- id
- key (UN, NN)
- account (NN)
- contact (NN)
- state, names, details, dates, location

Default value for 'key' should be generated, based on account, user name, id.

User account and the contact account must be in the same parent account. This should allow a contact in a bank "user1@bank.com" to have 2 (or more) identities in the bank risk department, trading department, treasury, ...

## Pool

Group of assets that are managed together:

- id
- account (NN)
- tag (NN)
- state, names, details, dates
- owner (contact)
- free_usage: boolean
- free_cpu: boolean

Account + tag should be unique.

## Asset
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

## Asset Permission
- user (NN)
- asset (NN)
- access (NN)
- state, dates

PK: user + asset

## Pool Permission
- user (NN)
- pool (NN)
- access (NN)
- state, dates

PK: user + pool

