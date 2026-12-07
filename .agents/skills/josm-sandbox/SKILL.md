---
name: josm-sandbox
description: Launch an isolated JOSM desktop to test Saarelai plugins, presets, MapCSS styles, and validator warnings and fixes without touching the user's regular JOSM profile.
---

# JOSM sandbox

From the repository root, run [the launcher](scripts/launch.py) in a desktop session:

```powershell
python .agents/skills/josm-sandbox/scripts/launch.py
```

Use `--java 'C:/path/to/jdk-25/bin/java.exe'` if `java` on PATH is the Java 21 build runtime. Repeat `--component <catalog-id>` to load only the resources under test. With no selection, the launcher loads all registered presets and validators. Select styles or plugins explicitly. For a plugin, build it first with its Gradle wrapper on JDK 21; `--component plugins/easy-pan` then loads the local distributable JAR through JOSM's plugin loader in the fresh profile.

Each launch uses the checksum-verified JOSM pin (downloaded if missing), fresh preferences/user data/cache/temp directories under the printed profile path, and a new synthetic layer with upload and download blocked. JOSM starts offline with the JVM exports needed to avoid the startup warning. Close the sandbox window normally; rerun after editing resources. Do not use the user's regular JOSM instance for this workflow.

## Check behavior in the desktop

- Find a case with JOSM search, for example `"saarelai:case"="validators/lgbtq-plus / fix / lgbtq:bi [node]"`. For a preset, select the matching geometry, open the preset, change a field, click **Apply**, and check the resulting tags.
- For a validator, select a case, run **Validation**, and check that rule's message. For a `fix` case, select the warning and click **Fix**; check the replacement tags. `review` cases should warn without an automated fix, and `no match` cases should not trigger that rule. Other JOSM checks may still warn. If you edit a flagged object, rerun validation before using **Fix**.
- For a style, compare matching and nonmatching objects with the style enabled. Remote icons or imagery may be missing offline even when local styling works.
- For direct automation, pass `--driver <Smoke.java>` to run a task-specific Java source file against the same JOSM JAR and profile. Have it call `MainApplication.main(args)` to forward the launcher’s startup options. Wait for the edit layer, do Swing interactions on the event-dispatch thread, and assert the resulting tags. Find `PresetDialog` by class (its title is selection-dependent) and use the validator panel’s **Validation** and **Fix** buttons. The driver must exit with a test result; the launcher bounds it to 60 seconds. If desktop controls aren't available, distinguish parser or data checks from an actual UI test.
