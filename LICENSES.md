# Licensing policy

Saarelai is a collection of independently maintained components. **No single license applies to the entire repository.**

For a component, use the license file and copyright or attribution notices in that component's directory. Preserve file-level notices and bundled third-party license texts. A component's license does not automatically apply to other components.

Shared repository files marked `LicenseRef-No-Grant` carry no reuse grant; ask the maintainer if permission is needed.

[REUSE.toml](REUSE.toml) records file-level defaults and exceptions, and [LICENSES/](LICENSES/) holds the full texts. This metadata does not change existing licenses.

## Component licensing

| Component scope        | License in Saarelai |
| ---------------------- | ------------------- |
| `plugins/arkki-snappi` | GPL-2.0-or-later    |
| `plugins/easy-pan`     | GPL-2.0-or-later    |
| `plugins/improve-node` | GPL-2.0-or-later    |
| `presets/*`            | CC0 1.0 Universal   |
| `styles/tiger-stripes` | CC0 1.0 Universal   |
| `validators/*`         | CC0 1.0 Universal   |

CC0 1.0 Universal is described at <https://creativecommons.org/publicdomain/zero/1.0/>.

Plugin JARs bundle the GPL texts. The [Improve Node icon](plugins/improve-node/images/mapmode/improvenode.svg) is CC0; third-party imagery in its demo is not covered by the plugin's GPL grant.

The bundled Gradle wrappers remain Apache-2.0, and the bundled GNU license texts may be copied verbatim.
