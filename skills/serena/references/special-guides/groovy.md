# Groovy Setup Guide

Groovy support in Serena is incomplete: it requires a functioning, JVM-based
Groovy language server provided as a JAR, either open source or a custom
implementation that speaks standard LSP.

## Configuration

Add the settings to `~/.serena/serena_config.yml` or `.serena/project.yml`:

```yaml
ls_specific_settings:
  groovy:
    ls_jar_path: '/path/to/groovy-language-server.jar'  # required, absolute path
    ls_java_home_path: '/usr/lib/jvm/java-21-openjdk'   # optional custom JAVA_HOME
    ls_jar_options: '-Xmx2G -Xms512m'                   # optional JVM options
```

- `ls_java_home_path`: Serena derives the executable (`bin/java.exe` on
  Windows, `bin/java` elsewhere) and validates that it exists; without it,
  Serena uses its bundled Java.
- `ls_jar_options`: passed to the JVM, for example heap bounds.

## Project layout

Best results need a standard Groovy/Gradle layout (`src/main/groovy`,
`src/test/groovy`, `build.gradle` or `build.gradle.kts`, `settings.gradle`,
Gradle wrapper) and a build that compiles successfully through Gradle or Maven.
Fix build errors in the build tool first.

Serena detects `*.groovy` and `*.gvy` files and starts one Groovy language
server process per project when needed.

## OSP use

Unless the environment already provides the JAR and a compiling project, treat
Groovy as unsupported and use file reads + grep. Installing or configuring the
JAR is environment setup, never work-item work.

## Source

Official Groovy setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/groovy_setup_guide_for_serena.html>.
