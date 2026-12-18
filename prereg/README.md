# Pre-registrations

One `PRE-NNNN.yaml` per planned experiment, committed before it is run. Schema: `schemas/prereg.schema.yaml`. Append-only.

When a hypothesis lists pre-registrations in its `prereg` field, each listed record must name that hypothesis in its own `hypothesis` field.

Routine work can omit `authorization`. If a pre-registration includes an
authorization ID, it must identify an existing authorization record. Only
consequential work requires that record to have status `granted`.
