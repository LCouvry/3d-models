#!/usr/bin/env python3
import argparse
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

from mesh_utils import make_cup, make_ring, number, tag, validate_mesh, write_stl
from layout_combinations import combination_summary, enumerate_combinations, generate_combination_svg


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


def validate_layout(config, bins):
    layout_config = config.get("layout")
    if not layout_config:
        return None
    drawer = config["drawer"]
    gap = float(config["composition"]["between_bins"])
    widths = [float(value) for value in layout_config.get("column_widths", [])]
    rows = layout_config.get("rows", [])
    if not widths or not rows or gap < 0 or any(width <= 0 for width in widths):
        raise ValueError("Agencement invalide : colonnes, rangées et jeu requis")
    bin_by_id = {item["id"]: item for item in bins}
    placements = []
    used_ids = set()
    row_depths = []
    for row_index, row in enumerate(rows):
        depth = float(row["depth"])
        identifiers = row.get("bin_ids", [])
        if depth <= 0 or len(identifiers) != len(widths):
            raise ValueError(f"Rangée {row_index + 1} invalide")
        row_depths.append(depth)
        for column_index, (width, identifier) in enumerate(zip(widths, identifiers)):
            item = bin_by_id.get(identifier)
            if item is None:
                raise ValueError(f"Bac inconnu dans l’agencement : {identifier}")
            if identifier in used_ids:
                raise ValueError(f"Bac utilisé plusieurs fois : {identifier}")
            if not math.isclose(float(item["width"]), width, rel_tol=0, abs_tol=1e-6) or not math.isclose(float(item["depth"]), depth, rel_tol=0, abs_tol=1e-6):
                raise ValueError(f"Dimensions incohérentes pour {identifier}")
            placements.append({
                "bin_id": identifier,
                "file": bin_filename(item),
                "row": row_index,
                "column": column_index,
                "width": width,
                "depth": depth,
                "height": float(item["height"]),
                "suggested_use": item.get("suggested_use", "Usage libre"),
            })
            used_ids.add(identifier)
    content_width = sum(widths) + gap * (len(widths) - 1)
    content_depth = sum(row_depths) + gap * (len(rows) - 1)
    margin_width = float(drawer["measured_inner_width"]) - content_width
    margin_depth = float(drawer["measured_inner_depth"]) - content_depth
    for margin, label in ((margin_width, "largeur"), (margin_depth, "profondeur")):
        if margin < 2 - 1e-6 or margin > 3 + 1e-6:
            raise ValueError(f"Marge globale en {label} hors de la plage 2–3 mm : {number(margin)} mm")
    column_positions = []
    x = margin_width / 2
    for width in widths:
        column_positions.append(x)
        x += width + gap
    row_positions = []
    y = margin_depth / 2
    for depth in row_depths:
        row_positions.append(y)
        y += depth + gap
    for placement in placements:
        placement["x"] = column_positions[placement["column"]]
        placement["y"] = row_positions[placement["row"]]
    return {
        "gap": gap,
        "column_widths": widths,
        "row_depths": row_depths,
        "content_width": content_width,
        "content_depth": content_depth,
        "global_margin_width": margin_width,
        "global_margin_depth": margin_depth,
        "placements": placements,
    }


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


def generate_layout_svg(config, layout):
    drawer = config["drawer"]
    drawer_width = float(drawer["measured_inner_width"])
    drawer_depth = float(drawer["measured_inner_depth"])
    origin_x = 70
    origin_y = 65
    width = origin_x + drawer_width + 80
    height = origin_y + drawer_depth + 115
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{number(width)}" height="{number(height)}" viewBox="0 0 {number(width)} {number(height)}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="20" y="25" font-family="sans-serif" font-size="17" font-weight="bold">BESTÅ — agencement recommandé (vue de dessus)</text>',
        '<text x="20" y="45" font-family="sans-serif" font-size="11">Arrière du tiroir en haut — cotes en millimètres — bacs indépendants</text>',
        f'<rect x="{origin_x}" y="{origin_y}" width="{number(drawer_width)}" height="{number(drawer_depth)}" fill="#FAFAFA" stroke="#333" stroke-width="1.5"/>',
        f'<line x1="{origin_x}" y1="52" x2="{number(origin_x + drawer_width)}" y2="52" stroke="#555"/>',
        f'<line x1="{origin_x}" y1="47" x2="{origin_x}" y2="57" stroke="#555"/>',
        f'<line x1="{number(origin_x + drawer_width)}" y1="47" x2="{number(origin_x + drawer_width)}" y2="57" stroke="#555"/>',
        f'<text x="{number(origin_x + drawer_width / 2)}" y="40" text-anchor="middle" font-family="sans-serif" font-size="11">Largeur utile : {number(drawer_width)} mm</text>',
        f'<line x1="55" y1="{origin_y}" x2="55" y2="{number(origin_y + drawer_depth)}" stroke="#555"/>',
        f'<line x1="50" y1="{origin_y}" x2="60" y2="{origin_y}" stroke="#555"/>',
        f'<line x1="50" y1="{number(origin_y + drawer_depth)}" x2="60" y2="{number(origin_y + drawer_depth)}" stroke="#555"/>',
        f'<text x="35" y="{number(origin_y + drawer_depth / 2)}" text-anchor="middle" transform="rotate(-90 35 {number(origin_y + drawer_depth / 2)})" font-family="sans-serif" font-size="11">Profondeur utile : {number(drawer_depth)} mm</text>',
    ]
    colors = ["#DCEAF7", "#DFF2E1", "#FCE8D5"]
    for placement in layout["placements"]:
        x = origin_x + placement["x"]
        y = origin_y + placement["y"]
        bin_width = placement["width"]
        bin_depth = placement["depth"]
        center_x = x + bin_width / 2
        center_y = y + bin_depth / 2
        color = colors[placement["column"] % len(colors)]
        usage = placement["suggested_use"].replace(" — agencement ajusté", "")
        if len(usage) > 25:
            usage = usage[:22] + "…"
        parts.extend([
            f'<rect x="{number(x)}" y="{number(y)}" width="{number(bin_width)}" height="{number(bin_depth)}" rx="6" fill="{color}" stroke="#445" stroke-width="1"/>',
            f'<text x="{number(center_x)}" y="{number(center_y - 14)}" text-anchor="middle" font-family="sans-serif" font-size="10" font-weight="bold">{escape(placement["bin_id"])}</text>',
            f'<text x="{number(center_x)}" y="{number(center_y + 2)}" text-anchor="middle" font-family="sans-serif" font-size="9">{number(bin_width)} × {number(bin_depth)} × {number(placement["height"])} mm</text>',
            f'<text x="{number(center_x)}" y="{number(center_y + 19)}" text-anchor="middle" font-family="sans-serif" font-size="9">{escape(usage)}</text>',
        ])
    note_y = origin_y + drawer_depth + 30
    parts.extend([
        f'<text x="{origin_x}" y="{number(note_y)}" font-family="sans-serif" font-size="11">Marges globales : largeur {number(layout["global_margin_width"])} mm ({number(layout["global_margin_width"] / 2)} mm/côté) ; profondeur {number(layout["global_margin_depth"])} mm ({number(layout["global_margin_depth"] / 2)} mm/côté).</text>',
        f'<text x="{origin_x}" y="{number(note_y + 20)}" font-family="sans-serif" font-size="11">Jeu entre les bacs : {number(layout["gap"])} mm. Contenu : {number(layout["content_width"])} × {number(layout["content_depth"])} mm, centré dans le tiroir.</text>',
        f'<text x="{origin_x}" y="{number(note_y + 40)}" font-family="sans-serif" font-size="11">Hauteurs conservées. Vérifiez la fermeture avec les objets avant d’imprimer la série.</text>',
        '</svg>',
    ])
    return "\n".join(parts) + "\n"


def layout_readme_lines(layout):
    if not layout:
        return []
    column_count = len(layout["column_widths"])
    header = "| Rangée | " + " | ".join(f"Colonne {index + 1}" for index in range(column_count)) + " |"
    separator = "|---|" + "---|" * column_count
    lines = [
        "### Plan coté et implantation",
        "",
        f"Le plan [`agencement.svg`](agencement.svg) place **{len(layout['placements'])} bacs indépendants** dans le tiroir. "
        f"Le contenu occupe **{number(layout['content_width'])} × {number(layout['content_depth'])} mm**, jeux inclus, et est centré.",
        "",
        f"- **Largeur** : marge globale de **{number(layout['global_margin_width'])} mm**, soit **{number(layout['global_margin_width'] / 2)} mm par côté**.",
        f"- **Profondeur** : marge globale de **{number(layout['global_margin_depth'])} mm**, soit **{number(layout['global_margin_depth'] / 2)} mm par côté**.",
        f"- **Jeu entre les bacs** : **{number(layout['gap'])} mm**. Les hauteurs ne sont pas modifiées.",
        "",
        header,
        separator,
    ]
    for row_index, depth in enumerate(layout["row_depths"]):
        row_placements = [item for item in layout["placements"] if item["row"] == row_index]
        row_placements.sort(key=lambda item: item["column"])
        label = "Arrière" if row_index == 0 else "Avant" if row_index == len(layout["row_depths"]) - 1 else f"Rangée {row_index + 1}"
        cells = [
            f"`{item['bin_id']}`<br>{number(item['width'])} × {number(item['depth'])} × {number(item['height'])} mm<br>{item['suggested_use']}"
            for item in row_placements
        ]
        lines.append(f"| {label} — {number(depth)} mm | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def combination_readme_lines(summary):
    if not summary:
        return []
    distribution = ", ".join(
        f"{count} {'gabarit' if count == '1' else 'gabarits'} : {summary['by_total_gauge_count'][count]}"
        for count in sorted(summary["by_total_gauge_count"], key=int)
    )
    if summary.get("exact_no_void"):
        count = summary["combination_count"]
        noun = "combinaison" if count == 1 else "combinaisons"
        verb = "remplit" if count == 1 else "remplissent"
        item_range = (
            f"{summary['min_item_count']} à {summary['max_item_count']}"
            if summary["max_item_count"] is not None
            else f"au moins {summary['min_item_count']}"
        )
        lines = [
            "### Remplissage exact du tiroir",
            "",
            f"Le SVG contient **{count} {noun} de gabarits** qui {verb} complètement le tiroir, "
            "avec répétition des empreintes et hauteurs ignorées.",
            "",
        ]
        for selected in summary.get("selected_combinations", []):
            quantities = ", ".join(
                f"**{item['quantity']} × {item['id']}**"
                for item in selected["gauges"]
            )
            lines.append(
                f"- `{selected['id']}` : {quantities} ; contenu **{number(selected['content_width_mm'])} × "
                f"{number(selected['content_depth_mm'])} mm**, marges globales **{number(selected['global_margin_width_mm'])} / "
                f"{number(selected['global_margin_depth_mm'])} mm**."
            )
        lines.extend([
            "",
            "Le filtre impose :",
            "",
            f"- **{item_range} gabarits** par combinaison ;",
            "- un **pavage exact des empreintes rectangulaires** : chaque rangée occupe toute la largeur du contenu "
            "et chaque gabarit occupe toute la profondeur de sa rangée ;",
            f"- une marge globale de **{number(summary['min_global_margin_mm'])} à {number(summary['max_global_margin_mm'])} mm** "
            f"en largeur et en profondeur, avec **{number(summary['gap_mm'])} mm** entre les gabarits et les rangées ;",
            "- aucun vide interne hors jeux configurés ; les **arrondis** ne sont pas comptés comme des vides ;",
            "- une implantation canonique par multi-ensemble, sans doubler les permutations.",
            "",
            f"Répartition par nombre total d’exemplaires : {distribution}.",
            "",
        ])
        return lines
    return [
        "### Catalogue de combinaisons de gabarits",
        "",
        f"Le SVG contient aussi **{summary['combination_count']} combinaisons de gabarits avec répétition**, avec un mini-plan "
        f"par multi-ensemble et une légende reliant les codes `01`–`{summary['gauge_type_count']:02d}` aux empreintes. "
        "Les hauteurs sont ignorées. Survolez une carte pour afficher les gabarits et leurs quantités.",
        "",
        "L’énumération utilise les règles suivantes :",
        "",
        "- chaque combinaison est un **multi-ensemble non vide de gabarits** : plusieurs exemplaires d’une même empreinte "
        "sont autorisés, sans tenir compte des hauteurs ;",
        "- les gabarits sont placés en **rangées horizontales, sans rotation** ; la profondeur d’une rangée est la plus grande "
        "profondeur de ses gabarits et les rangées sont centrées horizontalement ;",
        f"- le contenu est centré et respecte le dégagement de **{number(summary['edge_clearance_per_side_mm'])} mm par côté** "
        f"aux parois, soit une marge globale minimale de **{number(summary['min_global_margin_mm'])} mm**, sans marge maximale, "
        f"avec **{number(summary['gap_mm'])} mm** entre les gabarits et entre les rangées ;",
        "- une seule **implantation canonique** est affichée par multi-ensemble : les permutations et les autres implantations "
        "des mêmes quantités de gabarits ne sont pas dupliquées.",
        "",
        f"Répartition par nombre total d’exemplaires : {distribution}. Tous les multi-ensembles non vides dans la plage "
        "de nombre configurée qui admettent au moins une implantation respectant ces dégagements sont inclus ; "
        "ceux qui ne rentrent pas dans le tiroir ou hors de cette plage sont exclus. "
        "Ce document long est prévu pour être parcouru avec le défilement et le zoom du visualiseur SVG.",
        "",
    ]


def generate_readme(config, bins, gauges, validation, layout=None, combination_catalog=None):
    drawer = config["drawer"]
    printer = config["printer"]
    composition = config["composition"]
    geometry = config["geometry"]
    edge_clearance = composition["edge_clearance"]
    bin_gap = composition["between_bins"]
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
        "Les contrôles du générateur portent sur chaque pièce séparément et sur l’agencement recommandé.",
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
    if config.get("tpu"):
        lines.extend([
            "",
            "## Version TPU avec fond intérieur en TPU",
            "",
            f"Les {len(bins)} bacs sont aussi disponibles avec un insert TPU **uniquement dans le fond intérieur**, "
            "sans gabarit, dans [`TPU/README.md`](TPU/README.md). Chaque bac a un **fichier 3MF multimatériau "
            "dans `TPU/`, contenant le corps et le fond dans le même fichier**, sans STL TPU conservé. "
            "Les surfaces extérieures restent rigides et leurs dimensions sont inchangées.",
        ])
    lines.extend([
        "",
        "Les usages sont seulement des suggestions. Les bacs de 120 × 140 mm ou plus grands conviennent aux cartes "
        "standard couchées ; les plus petits formats sont plutôt destinés aux clés, piles et petits accessoires.",
        "",
        "## Agencement recommandé",
        "",
        *layout_readme_lines(layout),
        *combination_readme_lines(combination_catalog),
        "## Composer une autre composition",
        "",
        f"Pour toute autre composition, prévoyez au moins **{number(edge_clearance)} mm par côté** entre les bacs et les parois, et "
        f"**{number(bin_gap)} mm** entre deux bacs. Additionnez les largeurs, les espaces intermédiaires et les deux marges. "
        "Pour la profondeur, additionnez les profondeurs des rangées et les espaces, en tenant compte des obstacles réels.",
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
        "Le script utilise uniquement la bibliothèque standard Python et les fichiers locaux `mesh_utils.py` et "
        "`layout_combinations.py`. Il régénère les STL, `besta_organizer.scad`, les SVG et les rapports. Dans le source "
        "OpenSCAD, changez la variable `part` pour sélectionner une référence avant l’export.",
        "",
        "La section `combination_catalog` de `config.json` active l’énumération des combinaisons de gabarits en rangées, "
        "avec répétition et sans tenir compte des hauteurs. Le mode `exact_no_void` ne conserve que les pavages exacts ; "
        "`any_fit` conserve toutes les combinaisons qui rentrent dans les limites configurées. `enabled` à `false` "
        "rétablit uniquement le plan recommandé. "
        "Les dégagements viennent de `composition`, `max_global_margin` borne le mode exact et `min_items`/`max_items` "
        "bornent le nombre de gabarits par combinaison.",
        "",
        "## Contrôle effectué",
        "",
        f"Les {len(validation['files'])} maillages ont été vérifiés : arêtes partagées par deux triangles, orientation "
        "cohérente, une seule composante connexe et volume positif. Le détail est dans `validation.json`. "
        "Ce contrôle géométrique ne remplace ni une impression d’essai ni une vérification de la fermeture du tiroir.",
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
    layout = validate_layout(config, bins)
    combinations = enumerate_combinations(config, gauges)
    combination_catalog = combination_summary(combinations)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    geometry = config["geometry"]
    segments = int(geometry["corner_segments"])
    validation = {
        "units": "mm",
        "drawer_measurement": config["drawer"],
        "printer": config["printer"],
        "composition_clearance": config["composition"],
        "layout": layout,
        "combination_catalog": combination_catalog,
        "files": [],
    }
    catalog = {
        "drawer_measurement": config["drawer"],
        "composition_clearance": config["composition"],
        "layout": layout,
        "combination_catalog": combination_catalog,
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
    if combinations is not None:
        (out / "agencement.svg").write_text(
            generate_combination_svg(config, gauges, layout, combinations), encoding="utf-8"
        )
    elif layout:
        (out / "agencement.svg").write_text(generate_layout_svg(config, layout), encoding="utf-8")
    (out / "README.md").write_text(
        generate_readme(config, bins, gauges, validation, layout, combination_catalog), encoding="utf-8"
    )
    print(json.dumps({
        "output": str(out),
        "bins": len(bins),
        "gauges": len(gauges),
        "stl_files": len(validation["files"]),
        "layout_margins_mm": None if not layout else {
            "width": layout["global_margin_width"],
            "depth": layout["global_margin_depth"],
        },
        "combinations": None if combination_catalog is None else combination_catalog["combination_count"],
        "all_meshes_ok": all(report["ok"] for report in validation["files"]),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
