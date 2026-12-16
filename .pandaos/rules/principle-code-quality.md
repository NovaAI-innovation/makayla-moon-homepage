# Code Quality Rules

## Limits
Files: 300 lines. Functions: 50 lines. Params: 4. Nesting: 3 levels.

## Typing
Type every boundary and never widen to escape an error.
- **TypeScript:** no `any`. Strict mode. Zod at boundaries, `z.infer<typeof schema>` for the derived type.
  Use exhaustive `switch` with `never` for unions — no soft `else` fallbacks on critical logic.
- **Python:** annotate function signatures and dataclass/model fields. Pydantic at boundaries.
  No bare `Any` to silence a checker, and no untyped `dict` passed between layers as an ad-hoc record.

## Naming
Vars and functions: domain-specific. Booleans: `is/has/should/can`. Functions: verb+noun.
Constants: `SCREAMING_SNAKE_CASE`. Classes and components: `PascalCase`.
Use domain-specific names: `user`, `invoice`, `project` — never generic `data`, `result`, `item`, `handler`.
Event handlers describe the action: `handleProjectDelete`, not `handleClick`.
Follow the language's own file and identifier convention: `kebab-case.tsx` + camelCase in TypeScript,
`snake_case.py` + snake_case in Python. Do not carry one language's casing into the other.

## Patterns
Guard clauses over deep nesting — return early, keep it flat. Options objects for 5+ params.
Lookup tables over switch chains. No nested ternaries.

## Error Handling
Model expected failures as values, not control flow: the Result Pattern
(`{ ok: true, data } | { ok: false, error: string }`) in TypeScript, a typed exception
mapped to a response at the HTTP boundary in Python.
Domain-specific error messages: "Project not found", not "Something went wrong".
Never expose stack traces or internal details to the client.

## Comments
Comments explain WHY, not WHAT. No obvious comments like "// Get user" or "// Loop through items".
If the code is clear, no comment is needed.

## Anti-Patterns to Avoid
- No `utils` / `helpers` god files — use semantic names: `date-formatter.ts`, `validation_schemas.py`.
- No manual re-typing of DB fields — use `Pick<T, 'fields'>` or DTOs from a single source of truth.
- No identical try/catch blocks copied across files — use a shared error handler or the Result Pattern.
- No hardcoded test data in production paths — move mocks to `tests/factories` or DB seeds.
