import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape


CORE_NAMESPACE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
MATERIAL_NAMESPACE = "http://schemas.microsoft.com/3dmanufacturing/material/2015/02"
RELATIONSHIP_NAMESPACE = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT_TYPE_NAMESPACE = "http://schemas.openxmlformats.org/package/2006/content-types"
IDENTITY_TRANSFORM = "1 0 0 0 1 0 0 0 1 0 0 0"


def attribute(value):
    return escape(str(value), {'"': "&quot;", "'": "&apos;"})


def xml_number(value):
    value = float(value)
    if abs(value) < 0.0000000005:
        value = 0.0
    return f"{value:.9f}".rstrip("0").rstrip(".")


def mesh_bounds(mesh, offset):
    vertices = [
        tuple(vertex[axis] + offset[axis] for axis in range(3))
        for vertex in mesh.vertices
    ]
    return {
        "min": [min(vertex[axis] for vertex in vertices) for axis in range(3)],
        "max": [max(vertex[axis] for vertex in vertices) for axis in range(3)],
    }


def model_xml(parts, title, description, offset):
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<model unit="millimeter" xml:lang="en-US" xmlns="{CORE_NAMESPACE}" xmlns:m="{MATERIAL_NAMESPACE}">',
        f'  <metadata name="Title">{escape(title)}</metadata>',
        f'  <metadata name="Description">{escape(description)}</metadata>',
        "  <resources>",
    ]
    for index, part in enumerate(parts):
        group_id = index + 1
        lines.extend([
            f'    <m:colorgroup id="{group_id}">',
            f'      <m:color color="{attribute(part["color"])}"/>',
            "    </m:colorgroup>",
        ])
    objects = []
    for index, part in enumerate(parts):
        group_id = index + 1
        object_id = index + len(parts) + 1
        mesh = part["mesh"]
        name = part["name"]
        lines.extend([
            f'    <object id="{object_id}" type="model" name="{attribute(name)}" pid="{group_id}" pindex="0">',
            "      <mesh>",
            "        <vertices>",
        ])
        for vertex in mesh.vertices:
            coordinates = [vertex[axis] + offset[axis] for axis in range(3)]
            lines.append(
                f'          <vertex x="{xml_number(coordinates[0])}" y="{xml_number(coordinates[1])}" z="{xml_number(coordinates[2])}"/>'
            )
        lines.extend([
            "        </vertices>",
            "        <triangles>",
        ])
        for triangle in mesh.triangles:
            lines.append(
                f'          <triangle v1="{triangle[0]}" v2="{triangle[1]}" v3="{triangle[2]}"/>'
            )
        lines.extend([
            "        </triangles>",
            "      </mesh>",
            "    </object>",
        ])
        objects.append({
            "id": object_id,
            "name": name,
            "color_group_id": group_id,
            "color": part["color"],
            "role": part["role"],
            "vertices": len(mesh.vertices),
            "triangles": len(mesh.triangles),
            "bounds_mm": mesh_bounds(mesh, offset),
        })
    lines.extend([
        "  </resources>",
        "  <build>",
    ])
    for object_info in objects:
        lines.append(
            f'    <item objectid="{object_info["id"]}" transform="{IDENTITY_TRANSFORM}"/>'
        )
    lines.extend([
        "  </build>",
        "</model>",
        "",
    ])
    return "\n".join(lines), objects


def content_types_xml():
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<Types xmlns="{CONTENT_TYPE_NAMESPACE}">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        '</Types>\n'
    )


def relationships_xml():
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<Relationships xmlns="{RELATIONSHIP_NAMESPACE}">\n'
        '  <Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/>\n'
        '</Relationships>\n'
    )


def zip_info(name):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o600 << 16
    return info


def write_multimaterial_3mf(path, parts, title, description, offset=(0.0, 0.0, 0.0)):
    if not parts:
        raise ValueError("Un 3MF multimatériau doit contenir au moins une pièce")
    if len(offset) != 3:
        raise ValueError("Le décalage 3MF doit contenir trois coordonnées")
    names = set()
    for part in parts:
        if not part.get("name") or part["name"] in names:
            raise ValueError("Les noms de pièces 3MF doivent être uniques")
        names.add(part["name"])
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", part.get("color", "")):
            raise ValueError("Les couleurs 3MF doivent être au format #RRGGBB")
        if not part.get("role"):
            raise ValueError("Chaque pièce 3MF doit avoir un rôle matériau")
        if not part["mesh"].vertices or not part["mesh"].triangles:
            raise ValueError("Chaque pièce 3MF doit avoir un maillage non vide")
    offset = tuple(float(value) for value in offset)
    model, _ = model_xml(parts, title, description, offset)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    entries = {
        "[Content_Types].xml": content_types_xml(),
        "_rels/.rels": relationships_xml(),
        "3D/3dmodel.model": model,
    }
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in entries.items():
            archive.writestr(zip_info(name), content.encode("utf-8"))
    report = inspect_multimaterial_3mf(path, expected_parts=parts, offset=offset)
    if not report["ok"]:
        raise ValueError(f"3MF invalide : {path} — {report['errors']}")
    return report


def inspect_multimaterial_3mf(path, expected_parts=None, offset=(0.0, 0.0, 0.0)):
    from mesh_utils import Mesh, validate_mesh

    path = Path(path)
    errors = []
    objects = []
    entries = []
    build_items = 0
    with zipfile.ZipFile(path, "r") as archive:
        entries = sorted(archive.namelist())
        required = {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"}
        if not required.issubset(entries):
            errors.append("Entrées 3MF obligatoires manquantes")
        if archive.testzip() is not None:
            errors.append("Archive ZIP corrompue")
        try:
            root = ET.fromstring(archive.read("3D/3dmodel.model"))
            ET.fromstring(archive.read("[Content_Types].xml"))
            ET.fromstring(archive.read("_rels/.rels"))
        except (KeyError, ET.ParseError) as error:
            errors.append(f"XML illisible : {error}")
            return {"file": path.name, "format": "3MF", "entries": entries, "objects": [], "build_items": 0, "errors": errors, "ok": False}
    namespaces = {"c": CORE_NAMESPACE, "m": MATERIAL_NAMESPACE}
    if root.tag != f"{{{CORE_NAMESPACE}}}model" or root.attrib.get("unit") != "millimeter":
        errors.append("Racine ou unité 3MF invalide")
    resources = root.find("c:resources", namespaces)
    build = root.find("c:build", namespaces)
    if resources is None or build is None:
        errors.append("Resources ou build manquant")
        return {"file": path.name, "format": "3MF", "entries": entries, "objects": [], "build_items": 0, "errors": errors, "ok": False}
    groups = {}
    for group in resources.findall("m:colorgroup", namespaces):
        group_id = int(group.attrib["id"])
        colors = [color.attrib["color"] for color in group.findall("m:color", namespaces)]
        if group_id in groups or len(colors) != 1:
            errors.append(f"Groupe de couleur invalide : {group_id}")
        groups[group_id] = colors[0] if colors else None
    object_elements = resources.findall("c:object", namespaces)
    object_ids = [int(element.attrib["id"]) for element in object_elements]
    if len(object_ids) != len(set(object_ids)) or set(object_ids) & set(groups):
        errors.append("Identifiants de ressources 3MF dupliqués")
    items = build.findall("c:item", namespaces)
    build_items = len(items)
    item_ids = [int(item.attrib["objectid"]) for item in items]
    if len(items) != len(object_elements) or set(item_ids) != set(object_ids):
        errors.append("Les build items ne correspondent pas aux objets")
    if any(item.attrib.get("transform") != IDENTITY_TRANSFORM for item in items):
        errors.append("Les transforms des pièces ne sont pas alignés")
    if expected_parts is not None and len(expected_parts) != len(object_elements):
        errors.append("Nombre de pièces inattendu")
    for index, element in enumerate(object_elements):
        object_id = int(element.attrib["id"])
        name = element.attrib.get("name", "")
        group_id = int(element.attrib.get("pid", "0"))
        color = groups.get(group_id)
        if group_id not in groups or element.attrib.get("pindex") != "0" or not name:
            errors.append(f"Affectation matériau invalide pour l’objet {object_id}")
        mesh_element = element.find("c:mesh", namespaces)
        if mesh_element is None:
            errors.append(f"Maillage manquant pour l’objet {object_id}")
            continue
        mesh = Mesh()
        for vertex in mesh_element.findall("c:vertices/c:vertex", namespaces):
            mesh.vertex((float(vertex.attrib["x"]), float(vertex.attrib["y"]), float(vertex.attrib["z"])))
        for triangle in mesh_element.findall("c:triangles/c:triangle", namespaces):
            mesh.triangle(*(int(triangle.attrib[key]) for key in ("v1", "v2", "v3")))
        mesh_report = validate_mesh(mesh)
        if not mesh_report["ok"]:
            errors.append(f"Maillage invalide pour l’objet {object_id}")
        expected = expected_parts[index] if expected_parts is not None and index < len(expected_parts) else None
        if expected is not None:
            if name != expected["name"] or color != expected["color"]:
                errors.append(f"Nom ou couleur inattendu pour l’objet {object_id}")
            if len(mesh.vertices) != len(expected["mesh"].vertices) or len(mesh.triangles) != len(expected["mesh"].triangles):
                errors.append(f"Comptage de maillage inattendu pour l’objet {object_id}")
            expected_bounds = mesh_bounds(expected["mesh"], offset)
            for axis in range(3):
                if abs(mesh_report["bounds_mm"]["min"][axis] - expected_bounds["min"][axis]) > 1e-6 or abs(mesh_report["bounds_mm"]["max"][axis] - expected_bounds["max"][axis]) > 1e-6:
                    errors.append(f"Dimensions ou position inattendues pour l’objet {object_id}")
        objects.append({
            "id": object_id,
            "name": name,
            "color_group_id": group_id,
            "color": color,
            "role": expected["role"] if expected is not None else "",
            "vertices": len(mesh.vertices),
            "triangles": len(mesh.triangles),
            "bounds_mm": mesh_report["bounds_mm"],
            "dimensions_mm": mesh_report["dimensions_mm"],
            "volume_mm3": mesh_report["volume_mm3"],
            "watertight": mesh_report["watertight"],
            "consistent_orientation": mesh_report["consistent_orientation"],
            "connected_components": mesh_report["connected_components"],
            "positive_volume": mesh_report["positive_volume"],
            "mesh_ok": mesh_report["ok"],
        })
    if len({item["color"] for item in objects}) != len(objects):
        errors.append("Les couleurs des pièces ne sont pas distinctes")
    return {
        "file": path.name,
        "format": "3MF",
        "unit": "millimeter",
        "build_items": build_items,
        "objects": objects,
        "entries": entries,
        "offset_mm": list(offset),
        "errors": errors,
        "ok": not errors,
    }
