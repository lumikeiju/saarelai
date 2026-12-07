<!-- @format -->
<!-- SPDX-License-Identifier: GPL-2.0-or-later -->

# Improve Node

JOSM plugin for efficiently improving standalone nodes.

JOSM compatibility is declared in the plugin manifest. Improve Node is maintained in [Saarelai](https://github.com/lumikeiju/saarelai/tree/main/plugins/improve-node).

Build with JDK 21 using the included Gradle wrapper; the plugin's Java 21 bytecode runs on the Java 25 JOSM target.

## Usage

Select **Improve Node** in the map-mode toolbar. Set an optional mode shortcut in **Keyboard Shortcuts**.

- Hover near a standalone node to highlight it, then click its corrected position. Nodes in ways cannot be moved in this mode.
- Select one or more standalone nodes to limit the mode to that selection.
- Hold `Shift` to keep the current highlighted node locked while aiming.
- Hold `Ctrl` and click to add a new standalone node.
- Hold `Alt` and click to delete the highlighted standalone node if it is untagged.

## Build

Build with the included Gradle wrapper from this directory:

```powershell
.\gradlew.bat clean build
```

On Linux or macOS, run `./gradlew clean build`.

The development plugin update site is generated at:

```text
build/localDist/list
```

The distributable JAR is `build/dist/improve-node.jar`; the local-development JAR is `build/localDist/improve-node-dev.jar`. Add that file URL as a JOSM plugin update site in expert mode to load `Improve Node-dev` into a local JOSM instance.

There are currently no tracked unit tests; the build validates compilation and packaging.

## Versioning and releases

Improve Node keeps an independent version stream configured in `gradle.properties`. Releases use Saarelai's shared per-component process. Do not release from a component-specific workflow.

See the [Saarelai overview](../../README.md) and [contributor guide](../../CONTRIBUTING.md).

## License

Licensed under GPL-2.0-or-later. See [LICENSE](LICENSE) and the bundled [GPL v2](gpl-2.0.txt) and [GPL v3](gpl-3.0.txt) texts.

## Credits

[ImproveWayAccuracy](https://josm.openstreetmap.de/wiki/Help/Action/ImproveWayAccuracy) by [Alexander Kachkaev](https://github.com/kachkaev).

[ImproveWay](https://github.com/JOSM/improve-way) by [András Kolesár](https://github.com/kolesar-andras).

[Improve Node](https://github.com/lumikeiju/saarelai/tree/main/plugins/improve-node) by [Amy Bordenave](https://github.com/Lumikeiju).

[CC0 Improve Node icon](images/mapmode/improvenode.svg) is adapted from [JOSM's Improve Way Accuracy icon](https://github.com/JOSM/josm/commit/e086d24c37194e62978631e40e645f3bf1a4222f).
