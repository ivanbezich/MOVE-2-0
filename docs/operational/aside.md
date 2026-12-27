# Lightweight Side-Delegation (`cap-aside`)

**Lightweight Side-Delegation (`cap-aside`):**
- When the user prefixes a request with `/aside`, *"on the side"*, or *"by the way"*, invoke `capabilities/skills/aside/SKILL.md` (`cap-aside`) across any harness without requiring DAVINCI to be pre-loaded.
- Dispatch a minimal (`<=500`-token) atomic side-worker: **Mode A** (`read_only`) for side-questions and governance spot-audits, or **Mode B** (`bounded_write`) for non-overlapping housekeeping captures (such as `workbench/inbox/` notes or `seed.py new`) under the Disjoint-File Collision Guard and the 5 Red Lines.
