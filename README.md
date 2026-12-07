# Saarelai

![Saarelai](resources/main.png)

Saarelai is the home space for independently maintained JOSM mapping tools: plugins, tagging presets, MapCSS paint styles, validator rules, and related resources.

Like a workshop, Saarelai has a master artificer coordinating category stewards, each caring for one kind of tool.

## Organization

Each independently released item will live in its own directory under a category:

```text
plugins/<plugin-id>/
presets/<preset-id>/
styles/<style-id>/
validators/<rule-id>/
```

An item owns its source, assets, tests, JOSM metadata, and changelog. There is no Saarelai-wide component version: releases are versioned per item. [catalog/components.json](catalog/components.json) maps each component to its native version source, validation, artifact, and persistent stable path. Shared automation and repository instructions live at the root.

## Development

There is no single application runtime or root build. Use the instructions and pinned toolchain for the component being changed. The plugin build workflow uses JDK 21 for Gradle; resulting plugins declare Java 25 as their minimum runtime, matching the target JOSM installation. Run the root release-utility tests with:

```sh
python -m unittest discover -s scripts/tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow and [AGENTS.md](AGENTS.md) for repository-wide guidance.

### Test components in JOSM

Use the [JOSM sandbox](.agents/skills/josm-sandbox/SKILL.md) to test local presets and validators offline without changing your regular profile. Use `--component` to select individual components, including styles and built plugins.

To generate just the test layer, run from the repository root:

```sh
python scripts/generate_josm_test_data.py
```

Open `.cache/saarelai/josm-test-data.osm` in JOSM, then add the local resources under **Tagging Presets** or **Data Validator → Tag Checker Rules**. The synthetic layer blocks uploads and downloads. Use `--output` to change the output path; rerunning replaces the file.

Find cases by their `saarelai:case` tag. Preset cases cover each supported geometry and one field at a time. Validator cases expect a **fix**, a **review** warning, or **no match**; update these examples in [the generator](scripts/generate_josm_test_data.py) when rules change.

## Releases and JOSM catalogs

Develop on feature branches off `main`, then merge reviewed changes into `main`. Use the manual **Component release** workflow with `beta` to publish one item's built outputs to the output-only `beta` branch and create a GitHub prerelease. Beta assets include a checksummed package and source-commit provenance. Test the beta in JOSM, then run the workflow with `stable` to publish that exact artifact without rebuilding. Stable publication updates only that item's persistent raw URL on the output-only `stable` branch. See [catalog/README.md](catalog/README.md) for JOSM beta feed URLs, version preparation, dispatch inputs, environment configuration.

## Licensing

Saarelai gathers components with different licenses; there is no single license for the whole repository. See [LICENSES.md](LICENSES.md) and the license and attribution notices belonging to each component.
