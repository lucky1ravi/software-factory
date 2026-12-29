# App: Room Booking

# How we write code: every language

These are Ravindra's coding standards. In a file that exists, its own style comes first. Where the app doesn't follow a rule yet, keep to the rule in new code, and don't rewrite old code for it.

## In every language

- **Handle errors explicitly.** Never silently swallow an exception/error. Catch specific types, not everything. If you catch something you can't meaningfully handle, let it propagate or re-raise with added context — don't catch-and-ignore.
- **Comment the "why," not the "what."** Code should be readable enough that comments restating what a line does are unnecessary. Reserve comments for non-obvious reasoning, trade-offs, or warnings a future reader needs.
- **One responsibility per function/method.** If describing what a function does requires the word "and," that's a sign to split it.
- **No dead code.** Don't leave commented-out code, unused imports, or placeholder functions in delivered code.
- **Never hardcode secrets.** Credentials, API keys, and connection strings come from environment variables or a secrets manager — never inline, never committed.
- **Validate and sanitize external input.** Anything crossing a trust boundary (user input, API payloads, file uploads) gets validated before use.
- **Write tests for non-trivial logic.** Not for the sake of a coverage number — cover business logic and edge cases, not trivial getters/setters/pass-throughs.
- **Prefer composition over inheritance** when both would reasonably work.
- **Fail loudly, don't fail silently.** Don't let a bug hide behind a default value or an empty catch block.

## Data that is already there

- A database change that exists is never edited. Add a new one.
- A new change must work on a database that has rows in it, and keep them: give a new column a default or allow it to be empty, and fill it before you require it.
- Removing or altering data needs a requirement that asks for it.

## Security

The control program checks every change for unsafe code, passwords and keys written into the code, weak packages and licences. A serious finding comes back to be put right.

- Read passwords, keys and addresses from the settings or a secrets store.
- Give a database, a shell or a page values as values. Never paste them into the command as text.
- Check who the person is and what they may do on the server, for every request that reads or changes data.
- Never write personal data, passwords or tokens into logs.
- A new package needs a reason. Take a well-known one that is still looked after.

# How we write code: Java and Spring Boot

Build tool: **Maven**. Boilerplate reduction: **Lombok** is in use — see below for where it helps and where to be careful with it.

## Dependency injection
- **Constructor injection only.** `private final` fields plus Lombok's `@RequiredArgsConstructor` — never field injection (`@Autowired` directly on a field). Constructor injection makes dependencies explicit, lets a class be instantiated in tests without a Spring context, and fails fast at startup if a bean is missing instead of failing later at first use.

## Lombok — where to use it, where not to
- **DTOs and simple value classes:** `@Value` (or `@Getter` plus a manually-declared constructor) for immutable carriers is fine.
- **JPA entities: avoid `@Data`.** It generates `equals()`/`hashCode()`/`toString()` from all fields, which causes real problems on entities — lazy-loaded associations can trigger extra queries inside `toString()`, and `equals()`/`hashCode()` based on mutable fields breaks when an entity is used in a `Set` before and after its ID is assigned. On entities, use `@Getter`/`@Setter` explicitly, and hand-write `equals()`/`hashCode()` based on a stable business key (or the ID, once persisted).
- Prefer **Java records** over Lombok for simple, genuinely immutable DTOs (API request/response bodies) — they're a language feature, need no annotation processing, and communicate immutability unambiguously.

## Layering
- Standard **Controller → Service → Repository** layering. Controllers stay thin — request/response mapping and validation, no business logic.
- **Never expose JPA entities directly from a controller.** Map to a DTO (typically a record) at the boundary. This decouples the API contract from the persistence model, so a schema change doesn't silently break the API.

## Error handling
- Centralize exception handling with a `@RestControllerAdvice` class and `@ExceptionHandler` methods, rather than try/catch scattered through controller methods.
- Build a small custom exception hierarchy off a base application exception, so handlers can catch categories of failure meaningfully (e.g. `NotFoundException`, `ValidationException`) instead of generic `RuntimeException`.
- Return structured, consistent error responses (ideally RFC 7807 `application/problem+json`) rather than an ad hoc shape per endpoint.

## Validation
- Bean Validation annotations (`@NotNull`, `@Size`, `@Valid`, etc.) on request DTOs at the controller boundary, rather than hand-rolled validation checks scattered through service methods.

## Null handling
- Use `Optional<T>` for **return types** where "no value" is a legitimate outcome (e.g. a repository lookup by ID).
- Don't use `Optional` as a field type or a method parameter — it doesn't serialize cleanly and adds no value there; use `@Nullable` / plain null-checking instead.

## Testing
- **JUnit 5 + Mockito** for unit tests — mock collaborators, test one class's logic in isolation.
- **`@SpringBootTest` + Testcontainers** for integration tests, running against a real Postgres (or whatever the production database is) rather than H2. H2's SQL dialect and behavior diverge from real databases often enough that passing H2 tests doesn't guarantee production correctness. (If a project already standardizes on H2 for speed, that's a reasonable tradeoff to keep — just flag it.)

## Logging
- SLF4J via Lombok's `@Slf4j` on the class. Never `System.out.println` or `e.printStackTrace()`.

## Misc
- Standard Java naming: `PascalCase` classes, `camelCase` methods/fields, `SCREAMING_SNAKE_CASE` constants.
- Manage dependency versions through the Spring Boot BOM / `<dependencyManagement>` rather than pinning versions ad hoc in individual `<dependency>` entries.

# How we write code: React and TypeScript

Use only what the app already has.

## Components
- Functions with hooks only.
- One component in each file, and the file has its name (`OrderList.tsx`).
- Name the shape of the props with `interface Props` above the component.

## TypeScript
- Strict mode. No `any`: use `unknown` and narrow it.
- `interface` for object shapes, `type` for unions.

## State
- State of one screen part: `useState` or `useReducer`.
- Data from a server: TanStack Query, not `useEffect` with `useState`.
- Pass a value through at most two or three layers. After that, use Context.

## Folders
- One folder per feature (`features/orders/`), with its components, hooks and types.
- Shared logic goes into a hook named `useX`.

## Tests
- React Testing Library with Vitest or Jest. Test what a person sees and does.

## Safety and use by everyone
- An error boundary around each screen.
- Real buttons, labels and headings, so that a keyboard and a screen reader work.
- Never put text from people into the page as HTML. If there is no other way, clean it with DOMPurify first.

# App: Bench Tracker

# How we write code: every language

These are Ravindra's coding standards. In a file that exists, its own style comes first. Where the app doesn't follow a rule yet, keep to the rule in new code, and don't rewrite old code for it.

## In every language

- **Handle errors explicitly.** Never silently swallow an exception/error. Catch specific types, not everything. If you catch something you can't meaningfully handle, let it propagate or re-raise with added context — don't catch-and-ignore.
- **Comment the "why," not the "what."** Code should be readable enough that comments restating what a line does are unnecessary. Reserve comments for non-obvious reasoning, trade-offs, or warnings a future reader needs.
- **One responsibility per function/method.** If describing what a function does requires the word "and," that's a sign to split it.
- **No dead code.** Don't leave commented-out code, unused imports, or placeholder functions in delivered code.
- **Never hardcode secrets.** Credentials, API keys, and connection strings come from environment variables or a secrets manager — never inline, never committed.
- **Validate and sanitize external input.** Anything crossing a trust boundary (user input, API payloads, file uploads) gets validated before use.
- **Write tests for non-trivial logic.** Not for the sake of a coverage number — cover business logic and edge cases, not trivial getters/setters/pass-throughs.
- **Prefer composition over inheritance** when both would reasonably work.
- **Fail loudly, don't fail silently.** Don't let a bug hide behind a default value or an empty catch block.

## Data that is already there

- A database change that exists is never edited. Add a new one.
- A new change must work on a database that has rows in it, and keep them: give a new column a default or allow it to be empty, and fill it before you require it.
- Removing or altering data needs a requirement that asks for it.

## Security

The control program checks every change for unsafe code, passwords and keys written into the code, weak packages and licences. A serious finding comes back to be put right.

- Read passwords, keys and addresses from the settings or a secrets store.
- Give a database, a shell or a page values as values. Never paste them into the command as text.
- Check who the person is and what they may do on the server, for every request that reads or changes data.
- Never write personal data, passwords or tokens into logs.
- A new package needs a reason. Take a well-known one that is still looked after.

# How we write code: Java and Spring Boot

Build tool: **Maven**. Boilerplate reduction: **Lombok** is in use — see below for where it helps and where to be careful with it.

## Dependency injection
- **Constructor injection only.** `private final` fields plus Lombok's `@RequiredArgsConstructor` — never field injection (`@Autowired` directly on a field). Constructor injection makes dependencies explicit, lets a class be instantiated in tests without a Spring context, and fails fast at startup if a bean is missing instead of failing later at first use.

## Lombok — where to use it, where not to
- **DTOs and simple value classes:** `@Value` (or `@Getter` plus a manually-declared constructor) for immutable carriers is fine.
- **JPA entities: avoid `@Data`.** It generates `equals()`/`hashCode()`/`toString()` from all fields, which causes real problems on entities — lazy-loaded associations can trigger extra queries inside `toString()`, and `equals()`/`hashCode()` based on mutable fields breaks when an entity is used in a `Set` before and after its ID is assigned. On entities, use `@Getter`/`@Setter` explicitly, and hand-write `equals()`/`hashCode()` based on a stable business key (or the ID, once persisted).
- Prefer **Java records** over Lombok for simple, genuinely immutable DTOs (API request/response bodies) — they're a language feature, need no annotation processing, and communicate immutability unambiguously.

## Layering
- Standard **Controller → Service → Repository** layering. Controllers stay thin — request/response mapping and validation, no business logic.
- **Never expose JPA entities directly from a controller.** Map to a DTO (typically a record) at the boundary. This decouples the API contract from the persistence model, so a schema change doesn't silently break the API.

## Error handling
- Centralize exception handling with a `@RestControllerAdvice` class and `@ExceptionHandler` methods, rather than try/catch scattered through controller methods.
- Build a small custom exception hierarchy off a base application exception, so handlers can catch categories of failure meaningfully (e.g. `NotFoundException`, `ValidationException`) instead of generic `RuntimeException`.
- Return structured, consistent error responses (ideally RFC 7807 `application/problem+json`) rather than an ad hoc shape per endpoint.

## Validation
- Bean Validation annotations (`@NotNull`, `@Size`, `@Valid`, etc.) on request DTOs at the controller boundary, rather than hand-rolled validation checks scattered through service methods.

## Null handling
- Use `Optional<T>` for **return types** where "no value" is a legitimate outcome (e.g. a repository lookup by ID).
- Don't use `Optional` as a field type or a method parameter — it doesn't serialize cleanly and adds no value there; use `@Nullable` / plain null-checking instead.

## Testing
- **JUnit 5 + Mockito** for unit tests — mock collaborators, test one class's logic in isolation.
- **`@SpringBootTest` + Testcontainers** for integration tests, running against a real Postgres (or whatever the production database is) rather than H2. H2's SQL dialect and behavior diverge from real databases often enough that passing H2 tests doesn't guarantee production correctness. (If a project already standardizes on H2 for speed, that's a reasonable tradeoff to keep — just flag it.)

## Logging
- SLF4J via Lombok's `@Slf4j` on the class. Never `System.out.println` or `e.printStackTrace()`.

## Misc
- Standard Java naming: `PascalCase` classes, `camelCase` methods/fields, `SCREAMING_SNAKE_CASE` constants.
- Manage dependency versions through the Spring Boot BOM / `<dependencyManagement>` rather than pinning versions ad hoc in individual `<dependency>` entries.

# How we write code: React and TypeScript

Use only what the app already has.

## Components
- Functions with hooks only.
- One component in each file, and the file has its name (`OrderList.tsx`).
- Name the shape of the props with `interface Props` above the component.

## TypeScript
- Strict mode. No `any`: use `unknown` and narrow it.
- `interface` for object shapes, `type` for unions.

## State
- State of one screen part: `useState` or `useReducer`.
- Data from a server: TanStack Query, not `useEffect` with `useState`.
- Pass a value through at most two or three layers. After that, use Context.

## Folders
- One folder per feature (`features/orders/`), with its components, hooks and types.
- Shared logic goes into a hook named `useX`.

## Tests
- React Testing Library with Vitest or Jest. Test what a person sees and does.

## Safety and use by everyone
- An error boundary around each screen.
- Real buttons, labels and headings, so that a keyboard and a screen reader work.
- Never put text from people into the page as HTML. If there is no other way, clean it with DOMPurify first.
