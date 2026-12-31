# Product today

Product is new. It was made from the factory's Android starter kit and has a first, empty screen. None of its own features exist yet.

## People

- **User:** the person whose phone it is. There is no sign-in.

## What it does

Nothing yet.

## How it is built

- **Android app:** Kotlin and Jetpack Compose with Material 3, in `app/`. Android 8 and newer.
- **No server.** The app has no internet permission. A feature that would need a server or another permission isn't possible without saying so first.
- **Test results:** `app/build/test-results/`.
- **Release:** GitHub builds an app file that can be tried on a phone. Putting it in a store is a person's step.

## How a new feature is added

1. Make a folder (package) for the feature under `app/src/main/java/com/example/product/`.
2. Keep the working-out apart from the screen, in plain Kotlin with its own tests.
3. Every control has a text or a content description, and every error says what to do.

Don't add libraries. If the feature can't be built without one, say so.

## Where tests go

- Acceptance tests: `app/src/test/java/acceptance/*Test.kt`.
- Unit and screen tests: `app/src/test/java/com/example/product/`.

Screen tests use Robolectric and run without a phone. Run them from the app's folder:

```
./gradlew testDebugUnitTest
```
