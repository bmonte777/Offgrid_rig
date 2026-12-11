import java.util.Properties

// Single-module build: this app/ folder is the Android application itself, so the assets that
// tools/build_app_data.py writes to app/src/main/assets/ land in the APK unchanged.
// Same plugin versions as the other Compose apps built on GitHub Actions (AGP 8.7.3, Kotlin 2.1.0, Gradle 8.11.1).
plugins {
    id("com.android.application") version "8.7.3"
    id("org.jetbrains.kotlin.android") version "2.1.0"
    id("org.jetbrains.kotlin.plugin.compose") version "2.1.0"
}

// Release signing: a fixed key kept outside the repo. The properties file (storeFile, storePassword,
// keyAlias, keyPassword) is ~/.android/offgridrig-signing.properties on this PC; CI writes one from
// GitHub secrets and points RIG_SIGNING at it. Without it, release builds fall back to the debug key.
val signingProps = Properties().apply {
    val path = System.getenv("RIG_SIGNING") ?: "${System.getProperty("user.home")}/.android/offgridrig-signing.properties"
    val f = File(path)
    if (f.isFile) f.inputStream().use { load(it) }
}

android {
    namespace = "com.example.offgridrig"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.example.offgridrig"
        minSdk = 26
        targetSdk = 35
        val run = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionCode = run
        versionName = "1.0.$run"
    }

    signingConfigs {
        if (signingProps.getProperty("storeFile") != null) {
            create("release") {
                storeFile = File(signingProps.getProperty("storeFile"))
                storePassword = signingProps.getProperty("storePassword")
                keyAlias = signingProps.getProperty("keyAlias")
                keyPassword = signingProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.findByName("release") ?: signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        compose = true
    }
    androidResources {
        // WebP renders are already compressed; storing them avoids a second pass
        noCompress += listOf("webp")
    }
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2024.12.01")
    implementation(composeBom)
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("androidx.datastore:datastore-preferences:1.1.1")
}
