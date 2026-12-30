# Product

An Android app, made from the factory's Android starter kit.

## Try it

- Every pull request and every change on `main` builds the app. Download `app-debug` from the run's page on GitHub and open it on an Android phone (Android 8 or newer).
- On your computer: open the folder in Android Studio, or run `./gradlew testDebugUnitTest assembleDebug` with JDK 21 and the Android SDK.

## Before it goes to a store

- Choose the `applicationId` in `app/build.gradle.kts`. A store never lets it change.
- Make a signing key and keep it outside this repository.
- Put your own icon in place of the system's one.
