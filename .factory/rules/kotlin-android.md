# How we write code: Kotlin for Android

Use only what the app already has.

## Screens
- Jetpack Compose functions. One screen in each file, and the file has its name.
- A screen shows state and reports what the person did. It doesn't work things out.
- State that must outlive a turn of the phone goes into a `ViewModel` or `rememberSaveable`.
- Texts that people see are in `res/values/strings.xml`.

## Kotlin
- `val` before `var`. No `!!`: handle the missing value.
- `data class` for data, `sealed interface` for a choice between states.
- Work that waits runs in a coroutine, never on the main thread.

## Folders
- One package per feature, such as `tasks/`, with its screens, state and data.

## Tests
- JUnit 4. Screen tests with Robolectric and the Compose test rule, with `@Config(sdk = [35])`, which runs on Java 17 and newer.
- Test what a person sees and does.

## Safety and use by everyone
- No permission and no library that the feature can do without.
- No secret, key or password in the app: anyone can read an app file.
- Every icon that does something has a content description. Touch targets are at least 48 dp.
