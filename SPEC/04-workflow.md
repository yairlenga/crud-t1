# Workflow

## Tables with "state"

Every entity that has "state" is processed via workflow (not edited directly)

### NEW

New records start in the "NEW" state

Actions:
- to ACTIVE (require approver)
- Creating records requires "create" permission.
- Update records in NEW state require "create"

### ACTIVE

Record is valid

Actions:
- to SUSPENDED (require update)
- to DISABLED (require disable)
- Editing (requires update)

### SUSPENDED

Record is temporary disabled

Actions:
- To ACTIVE (require update)
- To DISABLED (require disable)
- Editing (require update)

### DISABLED

Record is permanently disabled

Actions:
- To ACTIVE (require disable) - restore, make active
- to REMOVED (require remove)
- To SUSPENDED (require disable) - restore, but keep temporarily inactive

### REMOVED

Record does not have any additional references. Can only be re-introduced as NEW. Will not be included in reporting, etc.

Actions:
- To NEW (require admin)

