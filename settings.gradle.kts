pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "hvac-field-app"
include(":engine")
// The Android module needs the Android SDK and Google Maven. Build the engine alone with -PengineOnly.
if (!providers.gradleProperty("engineOnly").isPresent) {
    include(":app")
}
