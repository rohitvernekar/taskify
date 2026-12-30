# Scenario Coverage Checklist: Team Kanban Board

**Purpose**: Validates that every user story acceptance scenario, edge case, and backend contract
in this feature has explicit test coverage requirements defined — in sufficient detail to write
deterministic tests without guessing.
**Created**: 2026-11-27
**Feature**: [spec.md](../spec.md) · [contracts/api.md](../contracts/api.md)

**Review Ownership**: This checklist is a reviewer-owned requirements-quality review artifact.
Mark an item `[x]` only when the reviewer determines the requirements-quality criterion is satisfied.
**Marker Semantics**: `[x]` means the criterion has been reviewed and satisfied for requirements quality.
It does not mean implementation work is complete.

---

## US1 — View Projects and Kanban Board (P1)

- [ ] CHK001 - Does US1-AC1 specify the exact fields that must be visible on the user-selection prompt (name + role) with enough precision to assert field presence in an automated test, not just "visible"? [Clarity, Spec §US1-AC1, FR-001]
- [ ] CHK002 - Is the "three sample projects" assertion in US1-AC2 linked to FR-010 with a verifiable count (exactly 3) so a test can distinguish 2 or 4 projects from success? [Completeness, Spec §US1-AC2, FR-010]
- [ ] CHK003 - Does US1-AC3 define the required column order (left-to-right: To Do → In Progress → In Review → Done) precisely enough that an order-sensitive assertion can be derived from the requirement alone? [Clarity, Spec §US1-AC3, FR-004]
- [ ] CHK004 - Does US1-AC4 ("each task appears in exactly one column") define a data-integrity requirement testable via a backend round-trip GET, or does it rely solely on frontend rendering behavior? [Ambiguity, Spec §US1-AC4]

## US2 — Create and Assign Tasks (P2)

- [ ] CHK005 - Is "immediately" in US2-AC1 defined with a measurable threshold (e.g., within N seconds or within the same page-reload cycle) so the scenario is distinguishable from an eventual-consistency model? [Measurability, Spec §US2-AC1, SC-005]
- [ ] CHK006 - Does US2-AC2 reference the specific validation rules from FR-011 (required, non-whitespace, max 100 chars) so each validation rule produces a distinct test case requirement? [Traceability, Spec §US2-AC2, FR-011]
- [ ] CHK007 - Are the display requirements for assignee name and creator identity in US2-AC3 specified at both the API response level (fields in TaskResponse) and the UI card level (FR-007a), so backend and frontend tests can be derived independently? [Completeness, Spec §US2-AC3, FR-007a]
- [ ] CHK008 - Does US2-AC4 explicitly reference the 100-character maximum from FR-011 so the boundary value (101 chars) is unambiguous, rather than leaving "maximum allowed length" undefined within the scenario? [Traceability, Spec §US2-AC4, FR-011]

## US3 — Move Tasks Across Columns (P3)

- [ ] CHK009 - Does US3-AC1 specify whether "disappears from To Do and appears in In Progress" requires a server-confirmed state (via a subsequent GET) or trusts the PATCH response, so the right assertion target is clear? [Ambiguity, Spec §US3-AC1]
- [ ] CHK010 - Does US3-AC2 ("task remains in new column after refresh") define what constitutes a "refresh" (page reload, another user's GET, or board re-fetch) so the persistence test scenario is deterministic? [Clarity, Spec §US3-AC2]
- [ ] CHK011 - Is US3-AC3 ("move to current column → no visible change, no error") specified at the API contract level — does the contract define whether PATCH returns 200 with the unchanged task or a 4xx/no-op, so the assertion is unambiguous? [Ambiguity, Spec §US3-AC3, contracts §PATCH /tasks]
- [ ] CHK012 - Does US3-AC4 ("any of the other three columns") imply all 12 possible column transitions must be covered, or is a representative subset sufficient? Is this documented? [Measurability, Spec §US3-AC4, FR-006]
- [ ] CHK013 - Is the expected HTTP response (status code and body) for PATCH /tasks/{task_id} with an invalid column value (e.g., `"column": "backlog"`) specified in the contracts document? [Gap, contracts §PATCH /tasks/{task_id}]

## US4 — Comment on Tasks (P4)

- [ ] CHK014 - Does US4-AC1 enumerate the exact fields expected in the comment response (body, author object shape, is_edited flag, created_at format) so test assertions can be derived from the requirement alone without reading the schema? [Completeness, Spec §US4-AC1, FR-008]
- [ ] CHK015 - Is US4-AC2 ("chronological order, oldest first") linked to a specific sortable field (created_at ascending) in the contracts response, or does it leave "chronological" open to interpretation? [Clarity, Spec §US4-AC2, FR-009, contracts §GET /comments]
- [ ] CHK016 - Does US4-AC3 ("whitespace comment rejected") specify whether the rejection is a 422 from the API or a client-side-only validation, so the test layer (backend vs frontend) is unambiguous? [Ambiguity, Spec §US4-AC3, FR-011]
- [ ] CHK017 - Is the empty-state requirement in US4-AC4 (empty comments area) consistent with the empty-column requirement in US1-AC3 and the edge case for projects with no tasks — same pattern or different? [Consistency, Spec §US4-AC4, Edge Cases]

## Edge Case Coverage

- [ ] CHK018 - Is the "project with no tasks" edge case specified at the API level (GET /projects/{id}/tasks returns `[]`) AND at the UI level (four columns rendered with empty-state messages), so both backend and frontend tests are derivable? [Completeness, Spec §Edge Cases, FR-004]
- [ ] CHK019 - Is the "move to current column" edge case defined with a specific expected API behavior (200 with unchanged task, or no call made) so it can be tested without ambiguity? [Ambiguity, Spec §Edge Cases, FR-006]
- [ ] CHK020 - Is the "concurrent last-write-wins" edge case specified with enough precision to know the expected HTTP status code and response body when two PATCH requests race? Or is this scenario intentionally left untested? [Ambiguity, Spec §Edge Cases]
- [ ] CHK021 - Is the deletion confirmation requirement in FR-008b ("brief confirmation prompt MUST be shown") defined with specific criteria (content, dismissal method, timing) sufficient to derive a UI test requirement? [Ambiguity, Spec §FR-008b, Edge Cases]
- [ ] CHK022 - Is the "edit comment to empty/whitespace → preserve original" edge case cross-referenced to the PATCH /comments/{id} 422 contract so the original body field value is part of the test assertion? [Traceability, Spec §Edge Cases, contracts §PATCH /comments]
- [ ] CHK023 - Is the "no user identity selected" edge case defined for which specific endpoints return 401, and is it distinguished from the frontend's identity-gate redirect, so backend and frontend test requirements do not overlap? [Clarity, Spec §Edge Cases, FR-014, contracts §Authentication]

## Backend Contract Error Path Coverage

- [ ] CHK024 - Is a 404 test scenario specified for GET /api/v1/tasks/{task_id} when the task does not exist, in the same way 404 is specified for GET /api/v1/projects/{project_id}? [Gap, contracts §GET /tasks/{task_id}]
- [ ] CHK025 - Is a 401 test scenario specified for DELETE /api/v1/comments/{comment_id} when the X-User-Id header is missing, consistent with the authentication requirement applied to all write endpoints? [Gap, contracts §DELETE /comments/{comment_id}]
- [ ] CHK026 - Is a 404 test scenario specified for PATCH /api/v1/comments/{comment_id} when the comment does not exist? [Gap, contracts §PATCH /comments/{comment_id}]
- [ ] CHK027 - Is a 404 test scenario specified for GET /api/v1/tasks/{task_id}/comments when the task does not exist? [Gap, contracts §GET /tasks/{task_id}/comments]
- [ ] CHK028 - Does the contracts document specify the expected response format when PATCH /tasks/{task_id} is called with a completely empty body `{}` (422 is implied by FR-011 but not explicitly stated in contracts)? [Completeness, contracts §PATCH /tasks/{task_id}]
- [ ] CHK029 - Is a 401 test scenario specified for PATCH /api/v1/comments/{comment_id} when X-User-Id is missing, ensuring comment edit is auth-gated consistently with create and delete? [Gap, contracts §PATCH /comments/{comment_id}]

## Success Criteria Testability

- [ ] CHK030 - Is SC-001 ("move a task in under 5 seconds") defined with a measurement methodology (e.g., wall-clock from user action to board update) so it can produce a pass/fail result, not just a subjective observation? [Measurability, Spec §SC-001]
- [ ] CHK031 - Is SC-002 ("fully visible at 1280px without horizontal scroll") defined with specific browser and OS conditions so the test is reproducible across machines? [Measurability, Spec §SC-002]
- [ ] CHK032 - Is SC-004 ("three sample projects visible within 3 seconds of first launch") defined with a starting condition (cold Docker start, no DB cache) so the threshold is achievable and reproducible? [Ambiguity, Spec §SC-004]
- [ ] CHK033 - Is SC-008 ("100% of user inputs validated") paired with an exhaustive list of all input fields and their rules (FR-011) so coverage can be audited rather than assumed? [Completeness, Spec §SC-008, FR-011]

## Notes

- Mark items `[x]` only after review confirms the requirement-quality criterion is satisfied
- Leave items unchecked when they still require clarification, correction, or reviewer evaluation
- `/speckit-implement` reads checklist checkbox state as a gate and must not modify markers
- `checklists/requirements.md` has a separate built-in lifecycle maintained by `/speckit-specify` and `/speckit-clarify`
- **New test tasks**: For each gap found (CHK013, CHK024–CHK029), consider running `/speckit-tasks` with TDD enabled to generate corresponding backend test tasks
- Items marked `[Gap]` indicate missing requirements in the contracts document; items marked `[Ambiguity]` indicate existing requirements that are underspecified for test-writing purposes
