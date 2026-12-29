"""RDWorks parameter library (Param.lib) <-> rdworks/presets.yaml.

Format notes: rdworks/README.md. The defaults blocks in presets.yaml hold
every key RDWorks writes, in its order, so no key list is needed here.
"""
from __future__ import annotations

from typing import Any

import yaml

MODES = {"cut": ("Vector", "Cut"), "scan": ("Vector", "Scan"), "scan_bmp": ("Bmp", "Scan")}

# presets.yaml name -> RDWorks key. power_pct (min and max) is handled apart.
FIELDS = {
    "note": "Note",
    "output": "COM_Output",
    "speed_mm_s": "COM_Speed",
    "air": "COM_Blow",
    "interval_mm": "Eng_Space",
    "independent_output": "Eng_OptMode",
    "output_direct": "Eng_OptDirect",
    "negative_engrave": "Eng_Invert",
    "optimized_scan": "Eng_EnOptim",
    "through_mode": "Cut_ThroughMode",
}
REQUIRED = ("speed_mm_s", "power_pct")
POWER = ("COM_Pmin1", "COM_Pmax1")
HEADER_END = "presets:\n"


class PresetError(ValueError):
    """A preset or library that must not be turned into a file for RDWorks."""


def parse_lib(data: bytes) -> list[tuple[str, dict[str, str]]]:
    sections: list[tuple[str, dict[str, str]]] = []
    for line in data.decode("ascii").splitlines():
        if line.startswith("["):
            sections.append((line[1:line.rindex("]")], {}))
        elif line:
            key, value = line.split("=", 1)
            if key in sections[-1][1]:
                raise PresetError(f"{sections[-1][0]}: {key} appears twice")
            sections[-1][1][key] = value
    return sections


def _format(key: str, value, default) -> str:
    """Write value the way RDWorks writes this key; the default sets the type."""
    kind = type(default)
    if kind is float and type(value) in (int, float):
        return f"{value:.6f}"
    if kind in (bool, int, str) and type(value) is kind:
        if kind is bool:
            return "Yes" if value else "No"
        text = str(value)
        if text.isascii() and text.isprintable():
            return text
    raise PresetError(f"{key}: {value!r} is not a valid {kind.__name__}")


def _template(doc: dict, kind: str) -> dict:
    """Every key of one kind of preset with its default, in file order."""
    if kind not in MODES:
        raise PresetError(f"kind {kind!r} is not one of {', '.join(MODES)}")
    com_type, work_type = MODES[kind]
    d = doc["defaults"]
    return {**d["common"], "COM_Type": com_type, "COM_WorkType": work_type, **d[kind]}


def _keys(preset: dict, template: dict) -> dict[str, str]:
    values = dict(template)
    rest = {k: v for k, v in preset.items() if k not in ("name", "kind")}
    for field in REQUIRED:
        if field not in rest:
            raise PresetError(f"{field} is missing")
    power = rest.pop("power_pct")
    overrides: dict[str, Any] = dict(zip(POWER, power if isinstance(power, list) else (power, power), strict=True))
    overrides.update(rest.pop("raw", {}))
    for field, value in rest.items():
        if field not in FIELDS:
            raise PresetError(f"unknown field {field}")
        overrides[FIELDS[field]] = value
    for key, value in overrides.items():
        if key not in template:
            raise PresetError(f"{key} does not exist for this kind")
        values[key] = value
    out = {k: _format(k, v, template[k]) for k, v in values.items()}
    low, high = (float(out[k]) for k in POWER)
    if not 0 <= low <= high <= 100:
        raise PresetError(f"power {low:g} to {high:g} % is not a rising range within 0 to 100")
    if float(out["COM_Speed"]) <= 0:
        raise PresetError("speed must be above 0")
    return out


def build(source: str) -> bytes:
    """presets.yaml text -> Param.lib bytes."""
    doc = yaml.safe_load(source)
    lines: list[str] = []
    seen = set()
    for preset in doc["presets"]:
        name = preset["name"]
        if name in seen:
            raise PresetError(f"{name}: appears twice")
        seen.add(name)
        if not (name.isascii() and name.isprintable()) or set(name) & set("[]"):
            raise PresetError(f"{name!r}: name must be plain ASCII without [ ]")
        try:
            keys = _keys(preset, _template(doc, preset["kind"]))
        except ValueError as e:
            raise PresetError(f"{name}: {e}") from None
        lines += [f"[{name}]", *(f"{k}={v}" for k, v in keys.items()), ""]
    return "".join(f"{line}\r\n" for line in lines).encode("ascii")


def _value(text: str, default):
    if type(default) is bool:
        return {"Yes": True, "No": False}[text]
    if type(default) is float:
        number = float(text)
        return int(number) if number.is_integer() else number
    return type(default)(text)


def import_lib(data: bytes, source: str) -> str:
    """Param.lib bytes -> presets.yaml text, keeping the header and defaults of source."""
    doc = yaml.safe_load(source)
    kinds = {v: k for k, v in MODES.items()}
    names = {v: k for k, v in FIELDS.items()}
    presets = []
    for name, keys in parse_lib(data):
        kind = kinds[keys["COM_Type"], keys["COM_WorkType"]]
        template = _template(doc, kind)
        if odd := set(keys) ^ set(template):
            raise PresetError(f"{name}: unknown or missing keys {', '.join(sorted(odd))}")
        values = {k: _value(keys[k], template[k]) for k in template}
        low, high = (values.pop(k) for k in POWER)
        preset = {"name": name, "kind": kind, "speed_mm_s": values.pop("COM_Speed"),
                  "power_pct": low if low == high else [low, high]}
        if "Eng_Space" in values:
            preset["interval_mm"] = values.pop("Eng_Space")
        raw = {}
        for key, value in values.items():
            if value != template[key]:
                if key in names:
                    preset[names[key]] = value
                else:
                    raw[key] = value
        presets.append(preset | ({"raw": raw} if raw else {}))
    body = "\n".join(yaml.safe_dump([p], sort_keys=False, default_flow_style=False, width=200) for p in presets)
    text = source[:source.index("\n" + HEADER_END) + 1] + HEADER_END + body
    if build(text) != data:
        raise PresetError("the rebuilt library differs from the imported one")
    return text


def diff(old: bytes, new: bytes) -> list[str]:
    """What changed from old to new, one line per key, preset order of old then new."""
    a, b = dict(parse_lib(old)), dict(parse_lib(new))
    out = []
    for name, keys in a.items():
        if name not in b:
            out.append(f"{name}: removed")
            continue
        for key in {**keys, **b[name]}:
            x, y = keys.get(key, "(none)"), b[name].get(key, "(none)")
            if x != y:
                out.append(f"{name}: {key} {x} -> {y}")
    return out + [f"{name}: added" for name in b if name not in a]
