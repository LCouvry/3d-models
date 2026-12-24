import argparse
import copy
import json
import math
from pathlib import Path

from generate import generate_layout_svg, validate_config, validate_layout
from three_mf_utils import write_multimaterial_3mf
from mesh_utils import (
    make_cup,
    make_cup_with_bottom_pocket,
    make_prism,
    number,
    validate_mesh,
    write_stl,
)


def body_filename(item):
    return f"stl/{item['id']}_corps.stl"


def insert_filename(item):
    return f"stl/{item['id']}_fond_tpu.stl"


def multimaterial_filename(item):
    return f"3mf/{item['id']}.3mf"


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=0, abs_tol=1e-6)


def validate_tpu_config(config, bins):
    geometry = config["geometry"]
    tpu = config.get("tpu")
    if not tpu:
        raise ValueError("La section tpu est requise pour la version 2")
    wall = float(geometry["wall"])
    floor = float(geometry["floor"])
    radius = float(geometry["corner_radius"])
    layer = float(tpu["layer_thickness"])
    ledge = float(tpu["pocket_ledge"])
    clearance = float(tpu["fit_clearance"])
    if min(wall, floor, layer, ledge, clearance) <= 0:
        raise ValueError("Les épaisseurs TPU, la lèvre et le jeu doivent être positifs")
    specs = []
    for item in bins:
        width = float(item["width"])
        depth = float(item["depth"])
        height = float(item["height"])
        inner_width = width - 2 * wall
        inner_depth = depth - 2 * wall
        inner_radius = max(0.5, radius - wall)
        pocket_width = inner_width - 2 * ledge
        pocket_depth = inner_depth - 2 * ledge
        pocket_radius = max(0.5, inner_radius - ledge)
        insert_width = pocket_width - 2 * clearance
        insert_depth = pocket_depth - 2 * clearance
        insert_radius = max(0.5, pocket_radius - clearance)
        total_floor = floor + layer
        if min(
            inner_width,
            inner_depth,
            pocket_width,
            pocket_depth,
            insert_width,
            insert_depth,
            height - total_floor,
        ) <= 0:
            raise ValueError(f"Logement TPU trop grand pour {item['id']}")
        if insert_radius >= pocket_radius:
            raise ValueError(f"Jeu TPU insuffisant sur les arrondis de {item['id']}")
        specs.append({
            "item": item,
            "id": item["id"],
            "width": width,
            "depth": depth,
            "height": height,
            "wall": wall,
            "rigid_floor": floor,
            "layer_thickness": layer,
            "total_floor": total_floor,
            "pocket_ledge": ledge,
            "fit_clearance": clearance,
            "inner_width": inner_width,
            "inner_depth": inner_depth,
            "inner_radius": inner_radius,
            "pocket_width": pocket_width,
            "pocket_depth": pocket_depth,
            "pocket_radius": pocket_radius,
            "insert_width": insert_width,
            "insert_depth": insert_depth,
            "insert_radius": insert_radius,
            "body_file": body_filename(item),
            "insert_file": insert_filename(item),
            "multimaterial_file": multimaterial_filename(item),
        })
    return specs


def make_body(spec, config):
    geometry = config["geometry"]
    return make_cup_with_bottom_pocket(
        spec["width"],
        spec["depth"],
        spec["height"],
        spec["wall"],
        spec["rigid_floor"],
        spec["layer_thickness"],
        spec["pocket_ledge"],
        float(geometry["corner_radius"]),
        int(geometry["corner_segments"]),
    )


def make_insert(spec, config):
    return make_prism(
        spec["insert_width"],
        spec["insert_depth"],
        spec["layer_thickness"],
        spec["insert_radius"],
        int(config["geometry"]["corner_segments"]),
        z0=spec["rigid_floor"],
    )


def make_v1_body(spec, config):
    geometry = config["geometry"]
    return make_cup(
        spec["width"],
        spec["depth"],
        spec["height"],
        spec["wall"],
        spec["rigid_floor"],
        float(geometry["corner_radius"]),
        int(geometry["corner_segments"]),
    )


def assembly_report(spec, body_report, insert_report, v1_report):
    body_bounds = body_report["bounds_mm"]
    insert_bounds = insert_report["bounds_mm"]
    checks = {
        "external_dimensions_unchanged": all(
            close(body_report["dimensions_mm"][axis], value)
            and close(v1_report["dimensions_mm"][axis], value)
            for axis, value in enumerate((spec["width"], spec["depth"], spec["height"]))
        ),
        "insert_bottom_at_pocket_bottom": close(insert_bounds["min"][2], spec["rigid_floor"]),
        "insert_top_flush_with_finished_inner_floor": close(insert_bounds["max"][2], spec["total_floor"]),
        "insert_fits_pocket_with_configured_clearance": (
            close(spec["pocket_width"] - spec["insert_width"], 2 * spec["fit_clearance"])
            and close(spec["pocket_depth"] - spec["insert_depth"], 2 * spec["fit_clearance"])
            and spec["insert_width"] < spec["pocket_width"]
            and spec["insert_depth"] < spec["pocket_depth"]
        ),
        "insert_entirely_inside_external_body": all(
            insert_bounds["min"][axis] >= body_bounds["min"][axis] - 1e-6
            and insert_bounds["max"][axis] <= body_bounds["max"][axis] + 1e-6
            for axis in range(3)
        ),
        "rigid_floor_preserved_under_pocket": spec["rigid_floor"] > 0,
        "internal_floor_raised_by_tpu_thickness_only": close(
            spec["total_floor"] - spec["rigid_floor"], spec["layer_thickness"]
        ),
    }
    return {
        "id": spec["id"],
        "file": spec["multimaterial_file"],
        "body_file": spec["body_file"],
        "insert_file": spec["insert_file"],
        "multimaterial_file": spec["multimaterial_file"],
        "checks": checks,
        "ok": body_report["ok"] and insert_report["ok"] and v1_report["ok"] and all(checks.values()),
    }


def catalog_entry(spec):
    return {
        "id": spec["id"],
        "file": spec["multimaterial_file"],
        "body_file": spec["body_file"],
        "insert_file": spec["insert_file"],
        "multimaterial_file": spec["multimaterial_file"],
        "external_dimensions_mm": [spec["width"], spec["depth"], spec["height"]],
        "suggested_use": spec["item"].get("suggested_use", "Usage libre"),
        "rigid_floor_under_pocket_mm": spec["rigid_floor"],
        "tpu_layer_thickness_mm": spec["layer_thickness"],
        "finished_inner_floor_z_mm": spec["total_floor"],
        "usable_internal_height_mm": spec["height"] - spec["total_floor"],
        "pocket": {
            "width_mm": spec["pocket_width"],
            "depth_mm": spec["pocket_depth"],
            "corner_radius_mm": spec["pocket_radius"],
            "bottom_z_mm": spec["rigid_floor"],
            "top_z_mm": spec["total_floor"],
            "ledge_per_side_mm": spec["pocket_ledge"],
        },
        "insert": {
            "width_mm": spec["insert_width"],
            "depth_mm": spec["insert_depth"],
            "corner_radius_mm": spec["insert_radius"],
            "bottom_z_mm": spec["rigid_floor"],
            "top_z_mm": spec["total_floor"],
            "fit_clearance_per_side_mm": spec["fit_clearance"],
        },
    }


def generate_tpu_readme(config, specs, layout, validation):
    geometry = config["geometry"]
    tpu = config["tpu"]
    floor = float(geometry["floor"])
    layer = float(tpu["layer_thickness"])
    ledge = float(tpu["pocket_ledge"])
    clearance = float(tpu["fit_clearance"])
    total_floor = floor + layer
    lines = [
        "# Version 2 — fond intérieur en TPU",
        "",
        f"Cette version reprend les **{len(specs)} bacs indépendants** de la première version, **sans aucun gabarit**. "
        "Le TPU est uniquement un **insert dans le fond intérieur** : le dessous et les parois extérieures "
        "restent en matériau rigide et leurs dimensions extérieures sont inchangées.",
        "",
        "Pour une imprimante multimatériau, le livrable principal est **un fichier 3MF par bac** contenant "
        "le corps et le fond dans le même fichier, avec deux objets alignés et deux groupes de couleur distincts.",
        "",
        "## Cotes de l’insert et du logement",
        "",
        f"- **Fond rigide conservé sous le logement** : {number(floor)} mm.",
        f"- **Insert TPU** : {number(layer)} mm d’épaisseur, de `z = {number(floor)}` à `z = {number(total_floor)}` mm.",
        f"- **Lèvre rigide autour du logement** : {number(ledge)} mm par côté.",
        f"- **Jeu de montage** : {number(clearance)} mm par côté, soit {number(2 * clearance)} mm au total en largeur et en profondeur.",
        f"- **Fond intérieur fini** : `z = {number(total_floor)}` mm au lieu de `z = {number(floor)}` mm dans la version 1. "
        f"La hauteur utile intérieure est donc réduite de **{number(layer)} mm** ; la hauteur extérieure ne change pas.",
        "- L’insert affleure le fond intérieur fini. Le logement et le jeu sont prévus pour permettre un insert amovible ; "
        "faites un essai d’ajustage avant de lancer la série.",
        "",
        "## Fichiers par bac",
        "",
        "Chaque bac possède **un fichier 3MF multimatériau autonome** :",
        "",
        "- `3mf/<reference>.3mf` : fichier à importer pour l’impression multimatériau ;",
        "- il contient les objets alignés `<reference>_corps_rigide` et `<reference>_fond_interieur_tpu`, "
        "avec deux groupes de couleur séparés ;",
        "- les paires `stl/<reference>_corps.stl` et `stl/<reference>_fond_tpu.stl` sont conservées "
        "uniquement comme fichiers de secours pour une impression séparée.",
        "",
        "| Référence | Fichier 3MF principal | Dimensions externes L × P × H (mm) |",
        "|---|---|---:|",
    ]
    for spec in specs:
        lines.append(
            f"| `{spec['id']}` | `{spec['multimaterial_file']}` | "
            f"{number(spec['width'])} × {number(spec['depth'])} × {number(spec['height'])} |"
        )
    lines.extend([
        "",
        "Le catalogue détaillé, avec les cotes de chaque logement et de chaque insert, est dans "
        "[`catalog.json`](catalog.json).",
        "",
        "## Imprimer les deux matières ensemble",
        "",
        "1. Dans Snapmaker Orca, utilisez **File → Import → Import 3MF/STL…** et sélectionnez **un seul** "
        "fichier `3mf/<reference>.3mf`. N’utilisez pas **Open Project** : ce fichier générique ne contient pas "
        "les profils imprimante et processus de votre U1.",
        "2. Le fichier contient déjà les deux objets `*_corps_rigide` et `*_fond_interieur_tpu` dans le même build, "
        "alignés sur le plateau. Ne les séparez pas et ne les réorganisez pas indépendamment.",
        "3. Dans la liste des objets, vérifiez que les deux parties sont présentes et que deux filaments sont "
        "affectés. Les groupes de couleur bleu/orange distinguent le corps et le fond ; selon la version d’Orca, "
        "réaffectez manuellement le filament rigide au corps et le TPU au fond si nécessaire. Vérifiez aussi "
        "que les têtes et les filaments physiquement chargés correspondent aux affectations logicielles.",
        "4. Contrôlez l’aperçu couche par couche : le TPU doit apparaître **uniquement dans l’insert intérieur**, "
        f"entre `z = {number(floor)}` et `z = {number(total_floor)}` mm, jamais sur le dessous ou les parois extérieures.",
        "",
        "L’adhésion entre un matériau rigide et le TPU peut être plus faible que l’adhésion entre deux matériaux rigides. "
        "Le logement assure ici le maintien mécanique de l’insert ; ne comptez pas uniquement sur une soudure chimique. "
        "Le comportement de l’import et des interfaces dans Orca doit être vérifié sur un petit bac avant la série.",
        "",
        "## Fichiers STL de secours — impression séparée",
        "",
        "Les paires de `stl/` ne sont pas le workflow multimatériau principal. Pour un essai séparé, imprimez le corps en PLA ou PETG et l’insert en TPU séparément, puis placez "
        "l’insert dans son logement. Comme le STL de l’insert est aligné à `z = " + number(floor) + "` mm pour l’assemblage, "
        "utilisez **Drop to bed / Poser sur le plateau** pour l’impression séparée afin de le ramener à `z = 0` ; "
        "ne conservez pas ce décalage lors d’une impression seule. Cette méthode évite les changements de filament "
        "et permet de vérifier le jeu de montage. Si l’insert doit être immobilisé durablement, utilisez uniquement "
        "un adhésif compatible avec le TPU et le matériau du corps, après un essai sur une chute.",
        "",
        "## Réglages TPU pour le Snapmaker U1",
        "",
        "- Utilisez un TPU **90A Shore ou plus dur** compatible avec l’U1 ; le 95A est généralement plus facile à imprimer "
        "que le 90A, plus souple.",
        "- Séchez et conservez le TPU dans un contenant fermé avec dessiccant. Suivez les profils Snapmaker à jour et "
        "les recommandations de chargement manuel pour les TPU souples.",
        "- Désactivez la calibration dynamique de débit (**Dynamic Flow Calibration**) pour le TPU si elle est proposée.",
        f"- Commencez par un petit insert et vérifiez l’adhésion, le jeu et le retrait du bac avant d’imprimer les {len(specs)} formats.",
        "",
        "## Agencement dans le tiroir",
        "",
    ])
    if layout:
        lines.extend([
            f"Le plan [`agencement.svg`](agencement.svg) conserve exactement l’implantation de la version 1 : "
            f"contenu de **{number(layout['content_width'])} × {number(layout['content_depth'])} mm**, "
            f"marge globale de **{number(layout['global_margin_width'])} mm en largeur** et "
            f"**{number(layout['global_margin_depth'])} mm en profondeur**.",
            "",
        ])
    else:
        lines.extend(["Aucun agencement imposé n’est configuré.", ""])
    lines.extend([
        "## Régénérer cette version",
        "",
        "Depuis le dossier `3d-models/besta-drawer-bins` :",
        "",
        "```bash",
        "python3 generate_tpu.py --config config.json --out v2_tpu",
        "```",
        "",
        "Le script réutilise le catalogue et l’agencement de `config.json`. Il génère "
        f"**{len(specs)} fichiers 3MF principaux** et conserve les {len(validation['files'])} STL séparés de secours. "
        "Il ne génère **aucun fichier de gabarit**. L’écriture et la réouverture des archives sont assurées par "
        "`three_mf_utils.py`, uniquement avec la bibliothèque standard Python.",
        "",
        "## Contrôle effectué",
        "",
        f"Les **{len(validation['files'])} maillages sources** ({len(specs)} corps et {len(specs)} inserts) sont contrôlés : "
        "arêtes partagées, orientation cohérente, une seule composante connexe et volume positif. Les "
        f"**{validation['3mf_file_count']} fichiers 3MF** sont également vérifiés : deux objets et deux build items "
        "par fichier, groupes de couleur distincts, coordonnées alignées et dimensions conformes. Les contrôles "
        "vérifient aussi les dimensions extérieures inchangées, le jeu de l’insert et son affleurement au fond "
        "intérieur. Le détail est dans [`validation.json`](validation.json).",
        "",
        "Ces contrôles sont géométriques et structurels : **aucune impression physique ni aucun import 3MF dans "
        "Snapmaker Orca n’a été réalisé**. Validez un petit bac, l’affectation des deux filaments, l’insert et la "
        "fermeture du tiroir avant de lancer toute la série.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Génère les bacs BESTÅ avec insert de fond intérieur en TPU")
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().with_name("v2_tpu"))
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    bins, _ = validate_config(config)
    layout = validate_layout(config, bins)
    specs = validate_tpu_config(config, bins)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    generated = []
    multimaterial_jobs = []
    reports = []
    assemblies = []
    for spec in specs:
        body = make_body(spec, config)
        insert = make_insert(spec, config)
        v1_body = make_v1_body(spec, config)
        body_report = validate_mesh(body)
        insert_report = validate_mesh(insert)
        v1_report = validate_mesh(v1_body)
        body_report.update({"file": spec["body_file"], "kind": "corps_rigide_v2", "id": spec["id"]})
        insert_report.update({"file": spec["insert_file"], "kind": "fond_interieur_tpu_v2", "id": spec["id"]})
        reports.extend([body_report, insert_report])
        assembly = assembly_report(spec, body_report, insert_report, v1_report)
        assemblies.append(assembly)
        if not assembly["ok"]:
            raise ValueError(f"Assemblage TPU invalide : {spec['id']}")
        generated.append((spec["body_file"], body, f"{spec['id']}_corps"))
        generated.append((spec["insert_file"], insert, f"{spec['id']}_fond_tpu"))
        multimaterial_jobs.append((spec, body, insert))
    if len(generated) != 2 * len(specs) or any("gabarit" in relative for relative, _, _ in generated):
        raise ValueError("La version TPU doit contenir uniquement les corps et les inserts")
    for relative, mesh, name in generated:
        write_stl(out / relative, mesh, name)
    multimaterial_reports = []
    for spec, body, insert in multimaterial_jobs:
        brim = float(config["printer"]["brim"])
        offset = (spec["width"] / 2 + brim, spec["depth"] / 2 + brim, 0.0)
        parts = [
            {
                "name": f"{spec['id']}_corps_rigide",
                "mesh": body,
                "color": config["tpu"].get("rigid_color", "#4C78A8"),
                "role": "corps_rigide",
            },
            {
                "name": f"{spec['id']}_fond_interieur_tpu",
                "mesh": insert,
                "color": config["tpu"].get("tpu_color", "#F2A65A"),
                "role": "fond_interieur_tpu",
            },
        ]
        report = write_multimaterial_3mf(
            out / spec["multimaterial_file"],
            parts,
            title=spec["id"],
            description="Corps rigide et fond intérieur TPU alignés dans le même fichier 3MF",
            offset=offset,
        )
        report.update({"file": spec["multimaterial_file"], "id": spec["id"]})
        multimaterial_reports.append(report)
    if len(multimaterial_reports) != len(specs):
        raise ValueError("Chaque bac doit avoir un fichier 3MF multimatériau")
    v2_layout = copy.deepcopy(layout) if layout else None
    if v2_layout:
        by_id = {spec["id"]: spec for spec in specs}
        for placement in v2_layout["placements"]:
            spec = by_id[placement["bin_id"]]
            placement["file"] = spec["multimaterial_file"]
            placement["body_file"] = spec["body_file"]
            placement["insert_file"] = spec["insert_file"]
            placement["multimaterial_file"] = spec["multimaterial_file"]
    catalog = {
        "version": "2-tpu",
        "units": "mm",
        "primary_format": "3MF multimatériau",
        "scope": f"{len(specs)} bacs avec fond intérieur TPU, aucun gabarit",
        "drawer_measurement": config["drawer"],
        "tpu": config["tpu"],
        "rigid_floor_under_pocket_mm": float(config["geometry"]["floor"]),
        "layout": v2_layout,
        "bins": [catalog_entry(spec) for spec in specs],
    }
    validation = {
        "version": "2-tpu",
        "units": "mm",
        "primary_format": "3MF multimatériau",
        "scope": "fonds intérieurs TPU uniquement ; surfaces extérieures rigides",
        "drawer_measurement": config["drawer"],
        "tpu": config["tpu"],
        "rigid_floor_under_pocket_mm": float(config["geometry"]["floor"]),
        "layout": v2_layout,
        "3mf_file_count": len(multimaterial_reports),
        "stl_files": len(generated),
        "gauge_files": 0,
        "files": reports,
        "multimaterial_reports": multimaterial_reports,
        "assemblies": assemblies,
        "all_meshes_ok": (
            all(report["ok"] for report in reports)
            and all(item["ok"] for item in assemblies)
            and all(report["ok"] for report in multimaterial_reports)
        ),
    }
    (out / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out / "validation.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if v2_layout:
        (out / "agencement.svg").write_text(generate_layout_svg(config, v2_layout), encoding="utf-8")
    (out / "README.md").write_text(
        generate_tpu_readme(config, specs, v2_layout, validation), encoding="utf-8"
    )
    print(json.dumps({
        "output": str(out),
        "primary_format": "3MF multimatériau",
        "bins": len(specs),
        "3mf_files": len(multimaterial_reports),
        "rigid_bodies": len(specs),
        "tpu_inserts": len(specs),
        "stl_files": len(generated),
        "gauge_files": 0,
        "layout_margins_mm": None if not v2_layout else {
            "width": v2_layout["global_margin_width"],
            "depth": v2_layout["global_margin_depth"],
        },
        "all_meshes_ok": validation["all_meshes_ok"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
