<!--
Purpose: define the data this change introduces or alters.
Write: the .osp state files touched, the entities and their key fields, and the
lifecycle of each entity. Keep it brief — a change-level note, not a state
redesign.
Tier: [standard+] — required for standard and full.
-->

# 03 Data model

## State files and entities

- New or changed files: <.osp/... paths, or "none">
- Entities: <entity with key fields, or "none">

## Lifecycle

| Entity | Created by | Read by | Conflict winner |
|---|---|---|---|
| <entity> | <role / step> | <consumer> | <file or layer that wins> |
