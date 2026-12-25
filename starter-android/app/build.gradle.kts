plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.example.product"
    compileSdk = 37

    defaultConfig {
        // Change this before the app goes to a store: it can't be changed afterwards.
        applicationId = "com.example.product"
        minSdk = 26
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }

    buildFeatures {
        compose = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    testOptions {
        // The screen tests run on the computer, without a phone or an emulator.
        unitTests.isIncludeAndroidResources = true
    }

    lint {
        abortOnError = true
    }
}

// The exact versions that go into the app file are kept in gradle.lockfile, and the
// factory checks them for known weak points. After a change here, write it again:
// ./gradlew app:dependencies --write-locks
configurations.configureEach {
    if (name == "releaseRuntimeClasspath") resolutionStrategy.activateDependencyLocking()
}

dependencies {
    val compose = platform("androidx.compose:compose-bom:2026.09.00")
    implementation(compose)
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation("androidx.compose.material3:material3")

    testImplementation(compose)
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18.1")
    testImplementation("androidx.compose.ui:ui-test-junit4")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
}
