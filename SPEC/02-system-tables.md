# System Tables

The following tables are only managed by admin users:

The 'active' indication indicates which entries can be referenced by new records and by updated records. Inactive entries can exist and be referenced by old records.


## Product
- tag (PK)
- active
- names, details

## Billing
- tag (PK)
- active
- lic_charge: boolean
- cpu_charge: boolean
- cpu_plan: token(12)

## Access
- tag (PK)
- active
- run: RUN, VIEW, NONE
- manage: OWNER, MANAGER, NONE

## Country
- tag (PK) - 3 letter code
- active
- names

## Region
- tag (PK)
- active
- country
- names

## Operators

The term "users" refers to business users of the application. Operators are the internal support team. Each operator can have different access to the system.

Implementation note:
- If the backend framework provides built-in users, groups, roles, and permissions, use those instead of generating an Operator table.
- For Django, operators are implemented using Django's built-in User, Group, and Permission models.
- If the backend framework does not provide equivalent auth/permission models, generate the Operator table below.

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

Informational: Expecting the following levels for operators:
- Viewer - can only view data (business users)
- Junior - can create new records, update existing records, or temporarily suspend records.
- Senior - can approve new records or disable records.
- Manager - can perform periodic cleanup by removing records, very infrequently, only when an account cancels.

All tables except "account" are considered "BASIC". Applying actions to accounts requires "ALL" permissions.
