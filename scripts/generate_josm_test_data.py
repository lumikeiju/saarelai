#!/usr/bin/env python3
"""Build a local JOSM dataset for testing Saarelai presets and validators."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import count
from pathlib import Path
from xml.etree import ElementTree as ET

from deploy import ROOT, ReleaseError, contained_path, load_registry


OUTPUT = ROOT / ".cache" / "saarelai" / "josm-test-data.osm"
GEOMETRIES = ("node", "way", "closedway", "relation", "multipolygon")
CASE_KEY = "saarelai:case"
TEXT_EXAMPLES = {
    "addr:city": "Example City",
    "addr:full": "12 Example Street, Unit 2, Example City, WA 98101",
    "addr:housenumber": "12",
    "addr:postcode": "98101",
    "addr:street": "Example Street",
    "addr:unit": "2",
    "arrow": "left;through",
    "building:colour": "brown",
    "building:height": "9",
    "building:levels": "3",
    "building:levels:underground": "1",
    "building:min_level": "1",
    "circumference": "1.2",
    "colour": "blue",
    "diameter": "38 cm",
    "diameter_crown": "6",
    "est_height": "8",
    "from": "Origin",
    "generator:solar:modules": "12",
    "genus": "Acer",
    "genus:en": "Maple",
    "genus:wikidata": "Q42292",
    "genus:wikipedia": "en:Maple",
    "gtfs:feed": "US-WA-KCM",
    "gtfs:route_id": "123",
    "gtfs:stop_id": "456",
    "height": "12",
    "length": "3",
    "light:height": "7",
    "local_ref": "A",
    "min_height": "3",
    "name": "Example Name",
    "network": "King County Metro",
    "network:short": "KCM",
    "network:wikidata": "Q6411393",
    "opening_hours": "Mo-Fr 09:00-17:00",
    "operator": "King County Metro",
    "operator:short": "KCM",
    "operator:wikidata": "Q6411393",
    "ref": "12",
    "ref:US-WA:SDOT": "12345",
    "road_marking": "lane_divider",
    "roof:colour": "gray",
    "roof:direction": "90",
    "roof:height": "2",
    "roof:levels": "1",
    "route_ref": "12;34",
    "source:lgbtq": "https://example.com/access",
    "species": "Acer × freemanii",
    "species:en": "Freeman Maple",
    "species:wikidata": "Q9577378",
    "species:wikipedia": "en:Acer × freemanii",
    "surface": "asphalt",
    "taxon": "Acer × freemanii ‘Morgan’",
    "taxon:en": "Indian Summer Maple",
    "taxon:wikidata": "Q18471108",
    "taxon:wikipedia": "en:Indian Summer Maple",
    "to": "Destination",
    "traffic_sign": "US:R1-1",
    "via": "Midpoint",
    "website": "https://example.com/",
    "width": "0.15",
}


@dataclass(frozen=True)
class Case:
    label: str
    geometry: str
    tags: dict[str, str]


def field_values(field: ET.Element) -> list[str]:
    kind = field.tag.rsplit("}", 1)[-1]
    if kind in {"combo", "multiselect"}:
        delimiter = field.get("delimiter", ";" if kind == "multiselect" else ",")
        values = [entry.attrib["value"] for entry in field.findall("{*}list_entry")]
        values.extend(field.get("values", "").split(delimiter))
    elif kind == "check":
        values = [field.get("value_on", "yes")]
        if field.get("disable_off") != "true":
            values.append(field.get("value_off", "no"))
    elif kind == "text":
        values = [field.get("default") or TEXT_EXAMPLES.get(field.attrib["key"], "Example text")]
    else:
        raise ValueError(f"Unsupported preset field: {kind}")
    return list(dict.fromkeys(value for value in values if value))


def preset_cases(path: Path) -> list[Case]:
    cases = []
    for item in ET.parse(path).iterfind(".//{*}item"):
        name = item.attrib["name"]
        geometries = item.attrib["type"].split(",") if "type" in item.attrib else GEOMETRIES
        fixed = {field.attrib["key"]: field.attrib["value"] for field in item.findall("{*}key")}
        variants = {}
        for field in item.iter():
            key = field.get("key")
            if key is not None and field.tag.rsplit("}", 1)[-1] != "key" and key not in fixed:
                for value in field_values(field):
                    variants[key, value] = None
        for geometry in geometries:
            if geometry not in GEOMETRIES:
                raise ValueError(f"{path.name}: unsupported preset type {geometry!r} on {name!r}")
            cases.append(Case(f"{name} [{geometry}] / baseline", geometry, fixed))
            for key, value in variants:
                cases.append(Case(f"{name} [{geometry}] / {key}={value}", geometry, {**fixed, key: value}))
    return cases


def validator_cases() -> dict[str, list[Case]]:
    contact = {
        "phone": "+1-202-555-0100", "mobile": "+1-202-555-0101", "sms": "+1-202-555-0102",
        "tty": "+1-202-555-0103", "fax": "+1-202-555-0104", "email": "test@example.com",
        "website": "https://example.com/",
    }
    for key in (
        "yelp", "tripadvisor", "linkedin", "facebook", "instagram", "twitter", "youtube", "telegram",
        "whatsapp", "viber", "skype", "foursquare", "pinterest", "tiktok", "mastodon",
    ):
        contact[key] = f"https://example.com/{key}"

    contact_cases = [
        Case(f"fix / {key} [{geometry}]", geometry, {key: value})
        for key, value in contact.items()
        for geometry in GEOMETRIES
    ]
    for key, value in contact.items():
        if key in {"phone", "mobile", "sms", "tty", "fax"}:
            existing = "+1-202-555-0199"
        elif key == "email":
            existing = "other@example.com"
        else:
            existing = "https://example.org/"
        contact_cases.append(Case(f"review / both {key} and contact:{key}", "node", {
            key: value, f"contact:{key}": existing,
        }))
    contact_cases.extend(
        Case(f"no match / website on {kind}", "relation", {"type": kind, "website": contact["website"]})
        for kind in ("route", "route_master")
    )
    contact_cases.append(Case("no match / both website keys on route", "relation", {
        "type": "route", "website": contact["website"], "contact:website": "https://example.org/",
    }))

    lgbtq_cases = []
    for geometry in GEOMETRIES:
        for old, new in (
            ("lgbtq:bi", "lgbtq:bisexual"), ("lgbtq:trans", "lgbtq:transgender"),
            ("lgbtq:non_binary", "non_binary"),
        ):
            lgbtq_cases.extend((
                Case(f"fix / {old} [{geometry}]", geometry, {old: "primary"}),
                Case(f"review / both {old} and {new} [{geometry}]", geometry, {old: "primary", new: "no"}),
            ))
        for key in ("lgbtq:women", "lgbtq:men"):
            lgbtq_cases.extend(
                Case(f"review / {key}={value} [{geometry}]", geometry, {key: value})
                for value in ("only", "primary", "yes", "welcome", "no")
            )
    lgbtq_cases.append(Case("no match / current transgender access", "node", {
        "amenity": "toilets", "female": "yes", "female:transgender": "yes",
    }))

    transport_cases = [
        Case(f"fix / bus=yes on {value} [{geometry}]", geometry, {key: value, "bus": "yes"})
        for geometry, key, value in (
            ("node", "highway", "bus_stop"), ("node", "public_transport", "platform"),
            ("way", "public_transport", "platform"), ("closedway", "public_transport", "platform"),
            ("way", "public_transport", "platform_edge"), ("closedway", "public_transport", "platform_edge"),
            ("relation", "public_transport", "stop_area"),
        )
    ]
    transport_cases.append(Case("no match / bus=yes on stop position", "node", {
        "public_transport": "stop_position", "bus": "yes",
    }))

    tiger = {
        "cfcc": "A41", "county": "Example, WA", "reviewed": "no", "name_base": "Example",
        "name_type": "St", "zip_left": "98101", "zip_right": "98101", "tlid": "123456789",
        "source": "TIGER/Line", "upload_uuid": "00000000-0000-4000-8000-000000000000",
        "separated": "no", "name_direction_prefix": "N", "name_direction_suffix": "SW",
        "name_base_1": "Other", "name_type_1": "Ave", "zip_left_1": "98102", "zip_right_1": "98102",
        "name_direction_prefix_1": "W", "name_direction_suffix_1": "NW", "mtfcc": "S1400",
    }
    tiger_cases = [
        Case(f"fix / tiger:{key} [{geometry}]", geometry, {"highway": "residential", f"tiger:{key}": value})
        for key, value in tiger.items()
        for geometry in ("way", "closedway")
    ]
    tiger_cases.append(Case("no match / TIGER key without highway", "way", {"tiger:cfcc": "A41"}))

    return {
        "validators/contact-prefix": contact_cases,
        "validators/lgbtq-plus": lgbtq_cases,
        "validators/public-transport": transport_cases,
        "validators/route-ref-reformatter": [
            *(Case(f"fix / comma-space route_ref [{geometry}]", geometry, {"route_ref": "12, 34, 56"})
              for geometry in GEOMETRIES),
            Case("no match / semicolon-separated route_ref", "node", {"route_ref": "12;34"}),
        ],
        "validators/seattle-city-light-pole": [
            Case("fix / STREETLIGHT=YES", "node", {"STREETLIGHT": "YES"}),
            Case("fix / ASSET_ID", "node", {"ASSET_ID": "12345"}),
            Case("fix / HEIGHT in feet", "node", {"HEIGHT": "25"}),
            Case("fix / fractional HEIGHT in feet", "node", {"HEIGHT": "25.5"}),
            Case("review / existing highway", "node", {"STREETLIGHT": "YES", "highway": "traffic_signals"}),
            Case("review / existing ref", "node", {"ASSET_ID": "12345", "ref": "54321"}),
            Case("review / existing height", "node", {"HEIGHT": "25", "height": "8"}),
            Case("review / nonnumeric HEIGHT", "node", {"HEIGHT": "unknown"}),
            Case("no match / STREETLIGHT=NO", "node", {"STREETLIGHT": "NO"}),
        ],
        "validators/tiger-cleanup": tiger_cases,
        "validators/typo-fixer": [
            *(Case(f"fix / healthcare:specialty [{geometry}]", geometry, {"healthcare:specialty": "cardiology"})
              for geometry in GEOMETRIES),
            *(Case(f"fix / seperate value on {key} [{geometry}]", geometry, {key: "seperate"})
              for key in (
                  "sidewalk", "sidewalk:left", "sidewalk:right", "sidewalk:both",
                  "cycleway", "cycleway:left", "cycleway:right", "cycleway:both",
              )
              for geometry in GEOMETRIES),
            Case("review / both healthcare specialty keys", "node", {
                "healthcare:specialty": "cardiology", "healthcare:speciality": "neurology",
            }),
            Case("review / seperate in free text", "node", {"name": "seperate"}),
            Case("no match / correct spelling", "node", {"healthcare:speciality": "cardiology", "sidewalk": "separate"}),
        ],
    }


class OsmFile:
    def __init__(self) -> None:
        self.root = ET.Element("osm", version="0.6", generator="Saarelai test data", upload="never", download="never")
        self.ids = count(-1, -1)
        self.elements = {kind: [] for kind in ("node", "way", "relation")}

    def element(self, kind: str, **attributes: str) -> ET.Element:
        element = ET.Element(kind, id=str(next(self.ids)), **attributes)
        self.elements[kind].append(element)
        return element

    def node(self, lon: float, lat: float) -> ET.Element:
        return self.element("node", lat=f"{lat:.7f}", lon=f"{lon:.7f}")

    def way(self, lon: float, lat: float, *, closed: bool = False) -> ET.Element:
        size = 0.00022
        vertices = [self.node(lon, lat), self.node(lon + size, lat)]
        if closed:
            vertices.extend((self.node(lon + size, lat + size), self.node(lon, lat + size), vertices[0]))
        way = self.element("way")
        for node in vertices:
            ET.SubElement(way, "nd", ref=node.attrib["id"])
        return way

    @staticmethod
    def tags(element: ET.Element, tags: dict[str, str]) -> None:
        for key, value in tags.items():
            ET.SubElement(element, "tag", k=key, v=value)

    @staticmethod
    def member(relation: ET.Element, item: ET.Element, role: str = "") -> None:
        ET.SubElement(relation, "member", type=item.tag, ref=item.attrib["id"], role=role)

    def relation(self, lon: float, lat: float, tags: dict[str, str]) -> ET.Element:
        if tags.get("public_transport") == "stop_area":
            tags.setdefault("type", "public_transport")
        relation = self.element("relation")
        kind = tags.setdefault("type", "site")
        if kind == "multipolygon":
            self.member(relation, self.way(lon, lat, closed=True), "outer")
        elif kind == "route_master":
            route_tags = {"type": "route", "route": tags.get("route_master", "bus")}
            route = self.relation(lon, lat, route_tags)
            tags.setdefault("route_master", route_tags["route"])
            self.tags(route, route_tags)
            self.member(relation, route)
        elif kind == "route":
            route_way = self.way(lon, lat)
            mode = tags.setdefault("route", "bus")
            rail = {"train": "rail", "tram": "tram", "light_rail": "light_rail", "monorail": "monorail"}
            if mode in rail:
                self.tags(route_way, {"railway": rail[mode]})
            elif mode == "ferry":
                self.tags(route_way, {"route": "ferry"})
            else:
                self.tags(route_way, {"highway": "residential"})
            self.member(relation, route_way)
        elif tags.get("public_transport") == "stop_area":
            for role in ("stop", "platform"):
                node = self.node(lon, lat)
                self.tags(node, {"public_transport": "stop_position" if role == "stop" else "platform"})
                self.member(relation, node, role)
                lon += 0.0001
        else:
            self.member(relation, self.node(lon, lat))
        return relation

    def add_case(self, component: str, case: Case, lon: float, lat: float) -> None:
        label = f"{component} / {case.label}"
        tags = {**case.tags, CASE_KEY: label}
        tags.setdefault("name", label)
        if case.geometry == "node":
            element = self.node(lon, lat)
        elif case.geometry in {"way", "closedway"}:
            element = self.way(lon, lat, closed=case.geometry == "closedway")
        else:
            if case.geometry == "multipolygon":
                tags.setdefault("type", "multipolygon")
            element = self.relation(lon, lat, tags)
        self.tags(element, tags)

    def tree(self) -> ET.ElementTree:
        for elements in self.elements.values():
            self.root.extend(elements)
        ET.indent(self.root)
        return ET.ElementTree(self.root)


def generate() -> tuple[ET.ElementTree, dict[str, int]]:
    osm = OsmFile()
    examples = validator_cases()
    totals = {}
    row = 0
    columns = 10
    for component in load_registry()["components"]:
        component_id = component["id"]
        if component["kind"] == "preset":
            cases = preset_cases(contained_path(ROOT, f"{component['path']}/{component['sourceFile']}"))
        elif component["kind"] == "validator":
            cases = examples.get(component_id, [])
        else:
            continue
        if not cases:
            raise ValueError(f"No test cases for {component_id}")
        for index, case in enumerate(cases):
            dy, column = divmod(index, columns)
            osm.add_case(component_id, case, -140 + column * 0.001, -(row + dy) * 0.001)
        row += (len(cases) + columns - 1) // columns + 1
        totals[component_id] = len(cases)
    return osm.tree(), totals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Output .osm file (replaces an existing file)")
    args = parser.parse_args()
    try:
        tree, totals = generate()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        tree.write(args.output, encoding="utf-8", xml_declaration=True)
    except (ReleaseError, ValueError, OSError, ET.ParseError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Wrote {sum(totals.values())} cases across {len(totals)} components to {args.output.resolve()}")


if __name__ == "__main__":
    main()
