#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

from mesh_utils import make_cup, make_ring, number, tag, validate_mesh, write_stl


def bin_filename(item):
    return f"stl/bacs/{item['id']}.stl"


def gauge_filename(gauge):
    return f"stl/gabarits/{gauge['id']}.stl"


def validate_config(config):
    bins = config.get("bins", [])
    if not bins:
        raise ValueError("Le catalogue doit contenir au moins un bac")
    geometry = config["geometry"]
    printer = config["printer"]
    drawer = config["drawer"]
    composition = config["composition"]
    if int(geometry["corner_segments"]) < 3:
        raise ValueError("corner_segments doit être au moins égal à 3")
    if min(geometry["wall"], geometry["floor"], geometry["gauge_height"], geometry["gauge_ring_width"]) <= 0:
        raise ValueError("Les épaisseurs doivent être positives")
    identifiers = set()
    footprints = set()
    for item in bins:
        identifier = item["id"]
        if identifier in identifiers:
            raise ValueError(f"Identifiant dupliqué : {identifier}")
        identifiers.add(identifier)
        width = float(item["width"])
        depth = float(item["depth"])
        height = float(item["height"])
        if min(width, depth, height) <= 0:
            raise ValueError(f"Dimensions invalides pour {identifier}")
        if min(width - 2 * geometry["wall"], depth - 2 * geometry["wall"], height - geometry["floor"]) <= 0:
            raise ValueError(f"Parois trop épaisses pour {identifier}")
        brim = printer["brim"]
        if width + 2 * brim > printer["build_volume_x"] or depth + 2 * brim > printer["build_volume_y"]:
            raise ValueError(f"{identifier} dépasse le plateau avec la jupe configurée")
        if height > printer["build_volume_z"]:
            raise ValueError(f"{identifier} dépasse la hauteur d'impression")
        edge = composition["edge_clearance"]
        if width + 2 * edge > drawer["measured_inner_width"] or depth + 2 * edge > drawer["measured_inner_depth"]:
            raise ValueError(f"{identifier} ne rentre pas dans les dimensions mesurées du tiroir")
        if height > drawer["measured_inner_height"]:
            raise ValueError(f"{identifier} dépasse la hauteur utile mesurée")
        footprints.add((width, depth))
    default_part = config.get("default_part", bins[0]["id"])
    if default_part not in identifiers:
        raise ValueError("default_part ne correspond à aucun bac")
    gauges = []
    for width, depth in sorted(footprints, key=lambda value: (-value[0], -value[1])):
        gauges.append({
            "id": f"gabarit_{tag(width)}x{tag(depth)}",
            "width": width,
            "depth": depth,
            "height": float(geometry["gauge_height"]),
            "ring_width": float(geometry["gauge_ring_width"]),
        })
    return bins, gauges


def generate_scad(config, bins, gauges):
    geometry = config["geometry"]
    lines = [
        "$fn = 48;",
        f"wall = {number(geometry['wall'])};",
        f"floor_thickness = {number(geometry['floor'])};",
        f"corner_radius = {number(geometry['corner_radius'])};",
        f"part = \"{config.get('default_part', bins[0]['id'])}\";",
        "",
        "module rounded_rect_2d(w, d, r) {",
        "  radius = max(0.1, min(r, min(w / 2 - 0.1, d / 2 - 0.1)));",
        "  offset(r = radius) square([w - 2 * radius, d - 2 * radius], center = true);",
        "}",
        "",
        "module rounded_prism(w, d, h, r) {",
        "  linear_extrude(height = h, convexity = 10) rounded_rect_2d(w, d, r);",
        "}",
        "",
        "module bin(w, d, h) {",
        "  difference() {",
        "    rounded_prism(w, d, h, corner_radius);",
        "    translate([0, 0, floor_thickness])",
        "      linear_extrude(height = h - floor_thickness + 0.2)",
        "        rounded_rect_2d(w - 2 * wall, d - 2 * wall, max(0.5, corner_radius - wall));",
        "  }",
        "}",
        "",
        "module ring_print(w, d, h, ring_width) {",
        "  difference() {",
        "    rounded_prism(w, d, h, corner_radius);",
        "    translate([0, 0, -0.1])",
        "      linear_extrude(height = h + 0.2)",
        "        rounded_rect_2d(w - 2 * ring_width, d - 2 * ring_width, max(0.5, corner_radius - ring_width));",
        "  }",
        "}",
        "",
    ]
    for index, item in enumerate(bins):
        prefix = "if" if index == 0 else "} else if"
        lines.extend([
            f"{prefix} (part == \"{item['id']}\") {{",
            f"  bin({number(item['width'])}, {number(item['depth'])}, {number(item['height'])});",
        ])
    for gauge in gauges:
        lines.extend([
            f"}} else if (part == \"{gauge['id']}\") {{",
            f"  ring_print({number(gauge['width'])}, {number(gauge['depth'])}, {number(gauge['height'])}, {number(gauge['ring_width'])});",
        ])
    lines.extend(["}", ""])
    return "\n".join(lines)


def generate_catalog_svg(config, bins):
    columns = 3
    card_width = 280
    card_height = 140
    width = 920
    height = 85 + ((len(bins) + columns - 1) // columns) * card_height
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="20" y="25" font-family="sans-serif" font-size="17" font-weight="bold">Bibliothèque de bacs indépendants — BESTÅ / Snapmaker U1</text>',
        '<text x="20" y="45" font-family="sans-serif" font-size="11">Chaque référence est un STL autonome. Ce catalogue n’impose aucune implantation dans le tiroir.</text>',
    ]
    for index, item in enumerate(bins):
        column = index % columns
        row = index // columns
        x = 20 + column * 295
        y = 65 + row * card_height
        parts.append(
            f'<rect x="{x}" y="{y}" width="{card_width}" height="125" rx="8" fill="#F7F9FB" stroke="#CCD5DD"/>'
        )
        scale = min(95.0 / item["width"], 60.0 / item["depth"])
        draw_width = item["width"] * scale
        draw_depth = item["depth"] * scale
        draw_x = x + 15 + (95 - draw_width) / 2
        draw_y = y + 35 + (60 - draw_depth) / 2
        parts.append(
            f'<rect x="{number(draw_x)}" y="{number(draw_y)}" width="{number(draw_width)}" height="{number(draw_depth)}" '
            'rx="5" fill="#DCEAF7" stroke="#46748E" stroke-width="1.5"/>'
        )
        parts.append(
            f'<text x="{x + 125}" y="{y +  30}" font-family="sans-serif" font-size="12" font-weight="bold">{escape(item["id"])}</text>'
        )
        parts.append(
            f'<text x="{x + 125}" y="{y + 50}" font-family="sans-serif" font-size="11">'
            f'{number(item["width"])} × {number(item["depth"])} × {number(item["height"])} mm</text>'
        )
        usage = item.get("suggested_use", "Usage libre")
        if len(usage) >  30:
            usage = usage[:27] + "…"
        parts.append(
            f'<text x="{x + 125}" y="{y + 72}" font-family="sans-serif" font-size="10">{escape(usage)}</text>'
        )
        parts.append(
            f'<text x="{x + 15}" y="{y + 112}" font-family="monospace" font-size="9">{escape(bin_filename(item))}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def generate_readme(config, bins, gauges, validation):
    drawer = config["drawer"]
    printer = config["printer"]
    composition = config["composition"]
    geometry = config["geometry"]
    measured_width = drawer["measured_inner_width"]
    measured_depth = drawer["measured_inner_depth"]
    measured_height = drawer["measured_inner_height"]
    edge_clearance = composition["edge_clearance"]
    bin_gap = composition["between_bins"]
    example_widths = [220, 140, 120]
    example_row_depth = 140
    example_width = sum(example_widths) + (len(example_widths) - 1) * bin_gap + 2 * edge_clearance
    example_total_depth = 2 * example_row_depth + bin_gap + 2 * edge_clearance
    highest_bin = max(item["height"] for item in bins)
    lines = [
        "# Bacs indépendants pour tiroir IKEA BESTÅ 60 × 15 × 40 cm",
        "",
        "## Principe",
        "",
        "Cette bibliothèque contient des **bacs autonomes à composer librement**. Il n’y a ni plateau commun, "
        "ni grille fixe, ni cloison obligatoire : imprimez seulement les références dont vous avez besoin et "
        "juxtaposez-les pour créer vos propres zones de rangement.",
        "",
        "## Cotes mesurées",
        "",
        "Les dimensions IKEA de 600 × 400 × 150 mm sont externes. La configuration utilise les **dimensions intérieures mesurées** "
        f"de **{number(drawer['measured_inner_width'])} × {number(drawer['measured_inner_depth'])} × {number(drawer['measured_inner_height'])} mm** "
        "(largeur × profondeur × hauteur).",
        "",
        "Vérifiez encore la fermeture avec les objets en place et tenez compte des arrondis, vis et passages de câbles. "
        "Les contrôles du générateur portent sur chaque pièce séparément, pas sur une combinaison imposée.",
        "",
        "## Catalogue de bacs",
        "",
        "| Référence / fichier STL | Dimensions externes L × P × H (mm) | Usage suggéré, modifiable |",
        "|---|---:|---|",
    ]
    for item in bins:
        lines.append(
            f"| `{bin_filename(item)}` | {number(item['width'])} × {number(item['depth'])} × {number(item['height'])} "
            f"| {item.get('suggested_use', 'Usage libre')} |"
        )
    lines.extend([
        "",
        "Les usages sont seulement des suggestions. Les bacs de 120 × 140 mm ou plus grands conviennent aux cartes "
        "standard couchées ; les plus petits formats sont plutôt destinés aux clés, piles et petits accessoires.",
        "",
        "## Composer votre propre agencement",
        "",
        f"Laissez de préférence **{number(composition['edge_clearance'])} mm** entre les bacs et les parois, et "
        f"**{number(composition['between_bins'])} mm** entre deux bacs. Pour une rangée, additionnez les largeurs, "
        "les espaces intermédiaires et les deux marges. Pour la profondeur, additionnez les profondeurs des rangées "
        "et les espaces, en tenant compte des obstacles réels.",
        "",
        f"Avec les cotes mesurées de **{number(measured_width)} × {number(measured_depth)} × {number(measured_height)} mm**, "
        f"**un exemple parmi d’autres** est une rangée de bacs de {number(example_widths[0])}, {number(example_widths[1])} et {number(example_widths[2])} mm "
        f"de large : {number(sum(example_widths))} + 2 × {number(bin_gap)} + 2 × {number(edge_clearance)} = **{number(example_width)} mm**. "
        f"Deux rangées de {number(example_row_depth)} mm de profondeur avec {number(bin_gap)} mm d’intervalle "
        f"et {number(edge_clearance)} mm de marge occupent **{number(example_total_depth)} mm**. Il reste ainsi "
        f"**{number(measured_width - example_width)} mm** en largeur, **{number(measured_depth - example_total_depth)} mm** en profondeur "
        f"et **{number(measured_height - highest_bin)} mm** au-dessus du bac le plus haut ({number(highest_bin)} mm). "
        "Vous pouvez remplacer une rangée par des bacs de 70 mm de profondeur ou laisser un espace libre ; ce calcul n’est pas un plan imposé.",
        "",
        "Utilisez des patins antidérapants ou du velcro sous les bacs si le tiroir coulisse brutalement. "
        "Ne coincez pas les câbles sous les bacs et vérifiez que les chargeurs ne dépassent pas la hauteur utile.",
        "",
        "## Gabarits d’empreinte",
        "",
    ])
    for gauge in gauges:
        lines.append(
            f"- `{gauge_filename(gauge)}` : contour de {number(gauge['width'])} × {number(gauge['depth'])} mm, "
            f"hauteur {number(gauge['height'])} mm."
        )
    lines.extend([
        "",
        "Imprimez uniquement les gabarits correspondant à votre future composition. Ils permettent de tester "
        "l’encombrement au sol avec peu de matière ; ils ne contrôlent ni la hauteur ni les obstacles internes.",
        "",
        "## Impression Snapmaker U1",
        "",
        f"- Importez chaque STL séparément dans Snapmaker OrcaSlicer, en millimètres. Le volume configuré est de "
        f"{number(printer['build_volume_x'])} × {number(printer['build_volume_y'])} × {number(printer['build_volume_z'])} mm.",
        "- Placez les bacs ouverture vers le haut, sans supports. Couche de 0,20 mm, 3 à 4 périmètres, remplissage de 15 à 20 %.",
        f"- Le générateur vérifie chaque pièce avec une jupe de {number(printer['brim'])} mm ; vérifiez aussi l’aperçu du slicer.",
        "- PLA suffit pour un usage léger ; PETG est conseillé pour les bacs à chargeurs ou soumis à des chocs.",
        "- Imprimez d’abord un gabarit, un petit bac et un grand bac, puis validez l’ajustage avant d’imprimer les autres.",
        "",
        "## Personnaliser la bibliothèque",
        "",
        "Ajoutez, retirez ou modifiez les entrées de `bins` dans `config.json`. Les dimensions sont en millimètres et "
        "chaque `id` doit être unique. Lancez ensuite :",
        "",
        "```bash",
        "python3 generate.py --config config.json --out .",
        "```",
        "",
        "Le script utilise uniquement la bibliothèque standard Python et le fichier local `mesh_utils.py`. "
        "Il régénère les STL, `besta_organizer.scad`, le catalogue SVG et les rapports. Dans le source OpenSCAD, "
        "changez la variable `part` pour sélectionner une référence avant l’export.",
        "",
        "## Contrôle effectué",
        "",
        f"Les {len(validation['files'])} maillages ont été vérifiés : arêtes partagées par deux triangles, orientation "
        "cohérente, une seule composante connexe et volume positif. Le détail est dans `validation.json`. "
        "Ce contrôle géométrique ne remplace ni une impression d’essai ni la mesure du tiroir.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Génère une bibliothèque de bacs BESTÅ indépendants")
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    bins, gauges = validate_config(config)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    geometry = config["geometry"]
    segments = int(geometry["corner_segments"])
    validation = {
        "units": "mm",
        "drawer_measurement": config["drawer"],
        "printer": config["printer"],
        "composition_clearance": config["composition"],
        "files": [],
    }
    catalog = {
        "drawer_measurement": config["drawer"],
        "composition_clearance": config["composition"],
        "bins": [],
        "gauges": [],
    }
    for item in bins:
        relative = bin_filename(item)
        mesh = make_cup(
            float(item["width"]),
            float(item["depth"]),
            float(item["height"]),
            float(geometry["wall"]),
            float(geometry["floor"]),
            float(geometry["corner_radius"]),
            segments,
        )
        report = validate_mesh(mesh)
        report.update({"file": relative, "kind": "bac", "id": item["id"]})
        validation["files"].append(report)
        if not report["ok"]:
            raise ValueError(f"Maillage invalide : {relative}")
        write_stl(out / relative, mesh, item["id"])
        catalog["bins"].append({
            "id": item["id"],
            "file": relative,
            "width": item["width"],
            "depth": item["depth"],
            "height": item["height"],
            "suggested_use": item.get("suggested_use", "Usage libre"),
        })
    for gauge in gauges:
        relative = gauge_filename(gauge)
        mesh = make_ring(
            gauge["width"],
            gauge["depth"],
            gauge["height"],
            gauge["ring_width"],
            float(geometry["corner_radius"]),
            segments,
        )
        report = validate_mesh(mesh)
        report.update({"file": relative, "kind": "gabarit", "id": gauge["id"]})
        validation["files"].append(report)
        if not report["ok"]:
            raise ValueError(f"Maillage invalide : {relative}")
        write_stl(out / relative, mesh, gauge["id"])
        catalog["gauges"].append({**gauge, "file": relative})
    (out / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out / "validation.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out / "besta_organizer.scad").write_text(
        generate_scad(config, bins, gauges), encoding="utf-8"
    )
    (out / "catalogue.svg").write_text(generate_catalog_svg(config, bins), encoding="utf-8")
    (out / "README.md").write_text(
        generate_readme(config, bins, gauges, validation), encoding="utf-8"
    )
    print(json.dumps({
        "output": str(out),
        "bins": len(bins),
        "gauges": len(gauges),
        "stl_files": len(validation["files"]),
        "all_meshes_ok": all(report["ok"] for report in validation["files"]),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
