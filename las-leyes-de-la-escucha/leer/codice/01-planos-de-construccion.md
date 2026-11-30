[← Anterior](00-presentacion.md) · [Índice](../README.md) · [Siguiente →](02-nucleo-identidad-y-censo-de-los-cielos.md)

# Códice, tomo I. Planos de construcción

Con qué se construye la aplicación y qué declara ante el sistema. Ver el capítulo 13.

## `settings.gradle.kts`

Módulos y orígenes de las bibliotecas.

```kotlin
pluginManagement {
  repositories {
    google()
    mavenCentral()
    gradlePluginPortal()
  }
}
dependencyResolutionManagement {
  repositoriesMode.set(
    RepositoriesMode.FAIL_ON_PROJECT_REPOS
  )
  repositories {
    google()
    mavenCentral()
    maven { url = uri("https://jitpack.io") }
  }
}

rootProject.name = "HJ8MEC Radio"
include(":app", ":core")
```

## `build.gradle.kts`

Versiones de las herramientas.

```kotlin
plugins {
  id(
    "com.android.application"
  ) version "8.5.2" apply false
  id(
    "org.jetbrains.kotlin.android"
  ) version "1.9.24" apply false
}
```

## `gradle.properties`

Ajustes de la construcción.

```properties
org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
```

## `core/build.gradle.kts`

El módulo del motor.

```kotlin
// Module :core of HJ8MEC Radio: reception, decoding,
// pass logging, orbits and satellite catalogues, no UI.
plugins {
  id("com.android.library")
  id("org.jetbrains.kotlin.android")
}

android {
  namespace = "com.hj8mec.core"
  compileSdk = 34

  defaultConfig {
    minSdk = 26
  }

  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }

  kotlinOptions {
    jvmTarget = "17"
  }
}

dependencies {
  // NORAD SGP4/SDP4 orbital propagator (used by
  // ham-radio satellite trackers)
  api("uk.me.g4dpz:predict4java:1.2.2")

  // Networking for CelesTrak TLE fetch and Gemini API
  // calls
  api("com.squareup.okhttp3:okhttp:4.12.0")
  api(
    "org.jetbrains.kotlinx:kotlinx-coroutines-andr" +
      "oid:1.8.1"
  )

  implementation("androidx.core:core-ktx:1.13.1")

  // Encrypted local storage for the user's Gemini API
  // key
  implementation(
    "androidx.security:security-crypto:1.0.0"
  )

  testImplementation("junit:junit:4.13.2")

  // The same transitive versions the app already
  // resolves: on its own the library would ask for
  // older ones.
  constraints {
    implementation(
      "androidx.annotation:annotation:1.8.0"
    )
    implementation(
      "androidx.lifecycle:lifecycle-common:2.8.4"
    )
    implementation(
      "androidx.lifecycle:lifecycle-runtime:2.8.4"
    )
    implementation(
      "androidx.collection:collection:1.4.0"
    )
  }
}
```

## `app/build.gradle.kts`

El módulo de las pantallas.

```kotlin
import java.util.Properties

plugins {
  id("com.android.application")
  id("org.jetbrains.kotlin.android")
}

// Release signing lives outside source control
// (keystore.properties + the .jks are both gitignored)
// — signingConfigs.release is only wired up when both
// are present, so a fresh checkout without them still
// builds a normal (unsigned) release for local testing.
val keystorePropsFile =
  rootProject.file("keystore.properties")
val keystoreProps = Properties().apply {
  if (keystorePropsFile.exists()) keystorePropsFile
    .inputStream().use { load(it) }
}

android {
  namespace = "com.hj8mec.radio"
  compileSdk = 34

  defaultConfig {
    applicationId = "com.hj8mec.radio"
    minSdk = 26
    targetSdk = 34
    versionCode = 2
    versionName = "2.1.0"
  }

  signingConfigs {
    if (keystorePropsFile.exists()) {
      create("release") {
        storeFile = rootProject.file(
          keystoreProps.getProperty("storeFile")
        )
        storePassword =
          keystoreProps.getProperty("storePassword")
        keyAlias = keystoreProps.getProperty("keyAlias")
        keyPassword =
          keystoreProps.getProperty("keyPassword")
      }
    }
  }

  buildTypes {
    release {
      isMinifyEnabled = false
      proguardFiles(
        getDefaultProguardFile(
          "proguard-android-optimize.txt"
        ),
        "proguard-rules.pro"
      )
      if (keystorePropsFile.exists()) {
        signingConfig =
          signingConfigs.getByName("release")
      }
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

  composeOptions {
    kotlinCompilerExtensionVersion = "1.5.14"
  }

  packaging {
    resources {
      excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
  }
}

dependencies {
  implementation("androidx.core:core-ktx:1.13.1")
  implementation(
    "androidx.lifecycle:lifecycle-runtime-ktx:2.8.4"
  )
  implementation(
    "androidx.lifecycle:lifecycle-viewmodel-compos" +
      "e:2.8.4"
  )
  implementation(
    "androidx.activity:activity-compose:1.9.1"
  )

  implementation(
    platform("androidx.compose:compose-bom:2024.06.00")
  )
  implementation("androidx.compose.ui:ui")
  implementation("androidx.compose.ui:ui-graphics")
  implementation(
    "androidx.compose.ui:ui-tooling-preview"
  )
  implementation("androidx.compose.material3:material3")
  implementation(
    "androidx.compose.material:material-icons-extended"
  )

  // Reception, decoding, pass logging, orbits and
  // catalogues (module core/).
  implementation(project(":core"))

  testImplementation("junit:junit:4.13.2")
  androidTestImplementation(
    "androidx.test.ext:junit:1.2.1"
  )
  androidTestImplementation(
    "androidx.test.espresso:espresso-core:3.6.1"
  )
  androidTestImplementation(
    platform("androidx.compose:compose-bom:2024.06.00")
  )
  androidTestImplementation(
    "androidx.compose.ui:ui-test-junit4"
  )

  debugImplementation("androidx.compose.ui:ui-tooling")
  debugImplementation(
    "androidx.compose.ui:ui-test-manifest"
  )
}
```

## `core/src/main/AndroidManifest.xml`

El manifiesto del núcleo.

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest />
```

## `app/src/main/AndroidManifest.xml`

El manifiesto de la aplicación.

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest
    xmlns:android=
        "http://schemas.android.com/apk/res/android">

  <uses-permission
      android:name="android.permission.INTERNET" />
  <uses-permission
      android:name=
          "android.permission.ACCESS_NETWORK_STATE" />
  <uses-permission
      android:name=
          "android.permission.ACCESS_FINE_LOCATION" />
  <uses-permission
      android:name=
          "android.permission.ACCESS_COARSE_LOCATION" />
  <uses-permission
      android:name="android.permission.RECORD_AUDIO" />

  <uses-feature
      android:name="android.hardware.sensor.compass"
      android:required="false" />
  <uses-feature
      android:name="android.hardware.sensor.gyroscope"
      android:required="false" />
  <uses-feature
      android:name="android.hardware.location.gps"
      android:required="false" />
  <uses-feature
      android:name="android.hardware.microphone"
      android:required="false" />
  <uses-feature
      android:name="android.hardware.usb.host"
      android:required="false" />

  <application
    android:allowBackup="true"
    android:icon="@mipmap/ic_launcher"
    android:label="@string/app_name"
    android:theme="@style/Theme.HJ8MECRadio"
    android:supportsRtl="true">

    <!--
    No USB_DEVICE_ATTACHED intent-filter here on
    purpose: that filter makes Android
    auto-launch this activity AND silently auto-grant
    USB permission the instant a matching
    SDR is plugged in — stealing it from whatever else
    (another app, a PC via a hub, etc.)
    might want it. The app now only opens the device
    when the user explicitly presses
    "INICIAR RECEPCIÓN" in ESCUCHA, requesting
    permission through the normal system dialog
    (see UsbSdrManager.requestPermission()) instead of
    grabbing it invisibly on connect.
    -->
    <activity
      android:name=".MainActivity"
      android:exported="true"
      android:screenOrientation="portrait"
      android:theme="@style/Theme.HJ8MECRadio">
      <intent-filter>
        <action
            android:name="android.intent.action.MAIN" />
        <category
            android:name=
                "android.intent.category.LAUNCHER" />
      </intent-filter>
    </activity>

    <provider
      android:name="androidx.core.content.FileProvider"
      android:authorities=
          "${applicationId}.fileprovider"
      android:exported="false"
      android:grantUriPermissions="true">
      <meta-data
        android:name=
            "android.support.FILE_PROVIDER_PATHS"
        android:resource="@xml/file_paths" />
    </provider>
  </application>
</manifest>
```

## `app/src/main/res/values/strings.xml`

El nombre visible.

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
  <string name="app_name">HJ8MEC Radio</string>
</resources>
```

## `app/src/main/res/values/themes.xml`

El tema del sistema.

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
  <style
      name="Theme.HJ8MECRadio"
      parent="android:Theme.Material.NoActionBar">
    <item name="android:statusBarColor">#0E1420</item>
    <item
        name="android:navigationBarColor">#18202E</item>
    <item name="android:windowBackground">#0E1420</item>
  </style>
</resources>
```

## `app/src/main/res/xml/file_paths.xml`

Las carpetas que se pueden compartir.

```xml
<?xml version="1.0" encoding="utf-8"?>
<paths
    xmlns:android=
        "http://schemas.android.com/apk/res/android">
  <!-- Covers every subfolder under
  getExternalFilesDir(null) — grabaciones, capturas,
    grabaciones_iq, grabaciones_audio,
    repetidores_audio, sstv, sesiones — with one entry,
    so a new capture/recording folder never needs a
    matching change here. -->
  <external-files-path name="app_files" path="." />
</paths>
```

## `app/src/main/res/xml/device_filter.xml`

Lista de aparatos USB. El manifiesto actual no la referencia.

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- Must stay in sync with KNOWN_SDR_DEVICES in
UsbSdrManager.kt -->
<resources>
  <usb-device vendor-id="3034" product-id="10290" />
  <!-- 0x0bda:0x2832 RTL-SDR -->
  <usb-device vendor-id="3034" product-id="10296" />
  <!-- 0x0bda:0x2838 RTL-SDR rebranded -->
  <usb-device vendor-id="7449" product-id="4353" />
  <!-- 0x1d19:0x1101 RTL-SDR (Onda) -->
  <usb-device vendor-id="3277" product-id="179" />
  <!-- 0x0ccd:0x00b3 Terratec Cinergy -->
  <usb-device vendor-id="7504" product-id="24713" />
  <!-- 0x1d50:0x6089 HackRF One -->
  <usb-device vendor-id="7504" product-id="24737" />
  <!-- 0x1d50:0x60a1 Airspy -->
  <usb-device vendor-id="7671" product-id="12304" />
  <!-- 0x1df7:0x3010 SDRplay RSP1 -->
</resources>
```

---

[← Anterior](00-presentacion.md) · [Índice](../README.md) · [Siguiente →](02-nucleo-identidad-y-censo-de-los-cielos.md)

© 2026 HJ8MEC · Texto: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) · Código: GPL-3.0-or-later · [Condiciones](../../../LICENCIA.md)
