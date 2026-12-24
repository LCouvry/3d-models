from xml.sax.saxutils import escape


PALETTE = ("#DCEAF7", "#DFF2E1", "#FCE8D5", "#E9E1F5", "#F7E1E8", "#E2F1F0", "#F3E9D2", "#E8EDF2")
TOLERANCE = 1e-6


def fmt(value):
    return f"{float(value):.6f}".rstrip("0").rstrip(".")


def _has_clearance(value, minimum):
    return value >= minimum - TOLERANCE


def _make_row_patterns(gauges, maximum_width, maximum_depth, gap):
    count = len(gauges)
    widths = [float(item["width"]) for item in gauges]
    depths = [float(item["depth"]) for item in gauges]
    patterns = []

    def generate(index, counts, item_count, weighted_width, depth):
        if index == count:
            if item_count:
                patterns.append((tuple(counts), weighted_width - gap, depth, item_count))
            return
        amount = 0
        while True:
            next_item_count = item_count + amount
            next_weighted_width = weighted_width + amount * (widths[index] + gap)
            if next_item_count and next_weighted_width - gap > maximum_width + TOLERANCE:
                break
            next_depth = max(depth, depths[index]) if amount else depth
            if next_depth > maximum_depth + TOLERANCE:
                if amount:
                    break
            else:
                counts.append(amount)
                generate(index + 1, counts, next_item_count, next_weighted_width, next_depth)
                counts.pop()
            amount += 1

    generate(0, [], 0, 0.0, 0.0)
    patterns.sort(key=lambda pattern: pattern[0])
    return patterns


def enumerate_combinations(config, gauges):
    settings = config.get("combination_catalog")
    if not settings or not settings.get("enabled", True):
        return None
    drawer_width = float(config["drawer"]["measured_inner_width"])
    drawer_depth = float(config["drawer"]["measured_inner_depth"])
    gap = float(config["composition"]["between_bins"])
    edge = float(config["composition"]["edge_clearance"])
    minimum_margin = 2 * edge
    if gap < 0 or edge < 0:
        raise ValueError("Paramètres de combinaisons invalides")
    maximum_content_width = drawer_width - minimum_margin
    maximum_content_depth = drawer_depth - minimum_margin
    if min(maximum_content_width, maximum_content_depth) <= 0:
        raise ValueError("Les dégagements doivent laisser une surface utile positive")
    count = len(gauges)
    widths = [float(item["width"]) for item in gauges]
    patterns = _make_row_patterns(gauges, maximum_content_width, maximum_content_depth, gap)
    if not patterns:
        return {
            "settings": {
                "edge_clearance": edge,
                "min_global_margin": minimum_margin,
                "gap": gap,
            },
            "gauge_count": count,
            "rows": [],
            "combinations": [],
        }
    found = {}

    def visit(start, vector, chosen, content_width, content_depth):
        if chosen:
            margin_width = drawer_width - content_width
            margin_depth = drawer_depth - content_depth
            if _has_clearance(margin_width, minimum_margin) and _has_clearance(margin_depth, minimum_margin):
                if vector not in found:
                    found[vector] = chosen
        for index in range(start, len(patterns)):
            counts, width, depth, _ = patterns[index]
            next_depth = depth if not chosen else content_depth + gap + depth
            if next_depth > maximum_content_depth + TOLERANCE:
                continue
            next_vector = tuple(amount + added for amount, added in zip(vector, counts))
            visit(
                index,
                next_vector,
                chosen + (index,),
                max(content_width, width),
                next_depth,
            )

    visit(0, (0,) * count, (), 0.0, 0.0)
    combinations = []
    for vector, chosen in sorted(found.items(), key=lambda entry: (sum(entry[0]), entry[0])):
        row_data = []
        for pattern_index in chosen:
            counts, width, depth, _ = patterns[pattern_index]
            items = []
            x = 0.0
            for gauge_index, amount in enumerate(counts):
                for copy in range(amount):
                    items.append({"gauge_index": gauge_index, "copy": copy + 1, "x": x})
                    x += widths[gauge_index] + gap
            row_data.append({
                "pattern": pattern_index,
                "counts": counts,
                "width": width,
                "depth": depth,
                "items": items,
            })
        content_width = max(row["width"] for row in row_data)
        content_depth = sum(row["depth"] for row in row_data) + gap * (len(row_data) - 1)
        margin_width = drawer_width - content_width
        margin_depth = drawer_depth - content_depth
        y = margin_depth / 2
        for row in row_data:
            row["x"] = margin_width / 2 + (content_width - row["width"]) / 2
            row["y"] = y
            y += row["depth"] + gap
        indices = [index for index, amount in enumerate(vector) if amount]
        combinations.append({
            "gauge_counts": vector,
            "gauge_indices": indices,
            "gauge_ids": [gauges[index]["id"] for index in indices],
            "item_count": sum(vector),
            "rows": row_data,
            "content_width": content_width,
            "content_depth": content_depth,
            "global_margin_width": margin_width,
            "global_margin_depth": margin_depth,
        })
    for index, combination in enumerate(combinations, 1):
        combination["id"] = f"C{index:05d}"
    return {
        "settings": {
            "edge_clearance": edge,
            "min_global_margin": minimum_margin,
            "gap": gap,
        },
        "gauge_count": count,
        "rows": patterns,
        "combinations": combinations,
    }


def combination_summary(catalog):
    if catalog is None:
        return None
    combinations = catalog["combinations"]
    by_total_count = {}
    by_distinct_count = {}
    for combination in combinations:
        total = str(combination["item_count"])
        distinct = str(len(combination["gauge_indices"]))
        by_total_count[total] = by_total_count.get(total, 0) + 1
        by_distinct_count[distinct] = by_distinct_count.get(distinct, 0) + 1
    return {
        "file": "agencement.svg",
        "gauge_type_count": catalog["gauge_count"],
        "rule": "multi-ensembles de gabarits avec répétition, rangées horizontales sans rotation, hauteurs ignorées, une implantation canonique par combinaison",
        "fit_rule": "aucune marge globale maximale ; seul le dégagement minimal aux parois est imposé",
        "height_independent": True,
        "repetition_allowed": True,
        "row_depth_rule": "profondeur maximale des gabarits de la rangée",
        "rows_centered_horizontally": True,
        "permutations_duplicated": False,
        "edge_clearance_per_side_mm": catalog["settings"]["edge_clearance"],
        "min_global_margin_mm": catalog["settings"]["min_global_margin"],
        "max_global_margin_mm": None,
        "gap_mm": catalog["settings"]["gap"],
        "combination_count": len(combinations),
        "by_total_gauge_count": by_total_count,
        "by_distinct_gauge_count": by_distinct_count,
    }


def _recommended_plan(config, layout, gauges, origin_x, origin_y, scale):
    drawer_width = float(config["drawer"]["measured_inner_width"])
    drawer_depth = float(config["drawer"]["measured_inner_depth"])
    parts = [
        f'<g transform="translate({fmt(origin_x)} {fmt(origin_y)}) scale({fmt(scale)})">',
        f'<rect x="0" y="0" width="{fmt(drawer_width)}" height="{fmt(drawer_depth)}" fill="#FAFAFA" stroke="#333" stroke-width="1.5"/>',
    ]
    by_footprint = {
        (float(item["width"]), float(item["depth"])): index
        for index, item in enumerate(gauges)
    }
    for placement in layout["placements"]:
        footprint = (float(placement["width"]), float(placement["depth"]))
        index = by_footprint[footprint]
        x = float(placement["x"])
        y = float(placement["y"])
        width = float(placement["width"])
        depth = float(placement["depth"])
        center_x = x + width / 2
        center_y = y + depth / 2
        color = PALETTE[index % len(PALETTE)]
        parts.extend([
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(width)}" height="{fmt(depth)}" rx="6" fill="{color}" stroke="#445" stroke-width="1"/>',
            f'<text x="{fmt(center_x)}" y="{fmt(center_y - 8)}" text-anchor="middle" font-family="sans-serif" font-size="14" font-weight="bold">{index + 1:02d}</text>',
            f'<text x="{fmt(center_x)}" y="{fmt(center_y + 10)}" text-anchor="middle" font-family="sans-serif" font-size="10">{fmt(width)} × {fmt(depth)} mm</text>',
        ])
    parts.append("</g>")
    return parts


def _combination_title(combination, gauges):
    labels = []
    for index, amount in enumerate(combination["gauge_counts"]):
        if not amount:
            continue
        label = gauges[index]["id"]
        if amount > 1:
            label += f" ×{amount}"
        labels.append(label)
    return f'{combination["id"]} — ' + ", ".join(labels)


def generate_combination_svg(config, gauges, layout, catalog):
    combinations = catalog["combinations"]
    drawer_width = float(config["drawer"]["measured_inner_width"])
    drawer_depth = float(config["drawer"]["measured_inner_depth"])
    settings = catalog["settings"]
    width = 1205
    legend_columns = 4
    legend_row_height = 25
    recommended_y = 340
    recommended_scale = 0.72
    catalog_title_y = 640
    cards_y = 710
    card_columns = 4
    card_width = 280
    card_height = 190
    card_gap_x = 15
    card_gap_y = 15
    card_rows = (len(combinations) + card_columns - 1) // card_columns
    svg_height = cards_y + card_rows * (card_height + card_gap_y) + 30
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{svg_height}" viewBox="0 0 {width} {svg_height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<title>BESTÅ — combinaisons de gabarits</title>',
        f'<desc>Combinaisons de gabarits avec répétition dans un tiroir de {fmt(drawer_width)} × {fmt(drawer_depth)} mm. Les hauteurs sont ignorées. Les codes 01 à {len(gauges):02d} sont définis dans la légende. Une implantation canonique est affichée par multi-ensemble ; les permutations ne sont pas dupliquées.</desc>',
        '<defs>',
        f'<g id="tiroir"><rect x="0" y="0" width="{fmt(drawer_width)}" height="{fmt(drawer_depth)}" fill="#FAFAFA" stroke="#333" stroke-width="1.5"/></g>',
    ]
    used_patterns = sorted({
        row["pattern"]
        for combination in combinations
        for row in combination["rows"]
    })
    gap = float(settings["gap"])
    for pattern_index in used_patterns:
        counts = catalog["rows"][pattern_index][0]
        parts.append(f'<g id="rangee-{pattern_index}">')
        x = 0.0
        for gauge_index, amount in enumerate(counts):
            item = gauges[gauge_index]
            item_width = float(item["width"])
            item_depth = float(item["depth"])
            color = PALETTE[gauge_index % len(PALETTE)]
            font_size = min(22.0, item_depth / 3)
            for _ in range(amount):
                parts.extend([
                    f'<rect x="{fmt(x)}" y="0" width="{fmt(item_width)}" height="{fmt(item_depth)}" rx="6" fill="{color}" stroke="#445" stroke-width="1.5"/>',
                    f'<text x="{fmt(x + item_width / 2)}" y="{fmt(item_depth / 2)}" text-anchor="middle" dominant-baseline="middle" font-family="sans-serif" font-size="{fmt(font_size)}" font-weight="bold" fill="#223">{gauge_index + 1:02d}</text>',
                ])
                x += item_width + gap
        parts.append("</g>")
    parts.extend([
        '</defs>',
        '<text x="20" y="28" font-family="sans-serif" font-size="18" font-weight="bold">BESTÅ — combinaisons de gabarits (vue de dessus)</text>',
        '<text x="20" y="50" font-family="sans-serif" font-size="11">Arrière du tiroir en haut — empreintes en millimètres — hauteurs ignorées</text>',
        f'<text x="20" y="74" font-family="sans-serif" font-size="11">{len(combinations)} combinaisons avec répétition — {len(gauges)} empreintes — hauteurs ignorées.</text>',
        f'<text x="20" y="94" font-family="sans-serif" font-size="11">Rangées horizontales ; profondeur de rangée = profondeur maximale de ses gabarits ; rangées centrées ; jeu de {fmt(gap)} mm.</text>',
        f'<text x="20" y="114" font-family="sans-serif" font-size="11">Dégagement aux parois : {fmt(settings["edge_clearance"])} mm par côté (marge globale minimale {fmt(settings["min_global_margin"])} mm), sans marge maximale. Une seule implantation canonique par multi-ensemble.</text>',
        f'<text x="20" y="142" font-family="sans-serif" font-size="13" font-weight="bold">Légende des {len(gauges)} gabarits — hauteurs ignorées</text>',
    ])
    for index, item in enumerate(gauges):
        column = index % legend_columns
        row = index // legend_columns
        x = 20 + column * 295
        y = 166 + row * legend_row_height
        color = PALETTE[index % len(PALETTE)]
        parts.extend([
            f'<rect x="{x}" y="{y - 11}" width="14" height="14" rx="3" fill="{color}" stroke="#667" stroke-width="0.7"/>',
            f'<text x="{x + 22}" y="{y}" font-family="sans-serif" font-size="10"><tspan font-weight="bold">{index + 1:02d}</tspan> — {escape(item["id"])} · {fmt(item["width"])} × {fmt(item["depth"])} mm</text>',
        ])
    parts.extend([
        '<text x="20" y="315" font-family="sans-serif" font-size="13" font-weight="bold">Agencement recommandé — empreintes (rappel)</text>',
    ])
    if layout:
        parts.extend(_recommended_plan(config, layout, gauges, 70, recommended_y, recommended_scale))
        parts.extend([
            f'<text x="480" y="365" font-family="sans-serif" font-size="11">Contenu : {fmt(layout["content_width"])} × {fmt(layout["content_depth"])} mm, jeux inclus.</text>',
            f'<text x="480" y="385" font-family="sans-serif" font-size="11">Marges globales : {fmt(layout["global_margin_width"])} mm en largeur et {fmt(layout["global_margin_depth"])} mm en profondeur.</text>',
            f'<text x="480" y="405" font-family="sans-serif" font-size="11">Jeu entre les gabarits : {fmt(layout["gap"])} mm. Hauteurs ignorées dans le catalogue.</text>',
            '<text x="480" y="425" font-family="sans-serif" font-size="11">Vérifiez la fermeture avec les objets avant d’imprimer la série.</text>',
        ])
    parts.extend([
        f'<text x="20" y="{catalog_title_y}" font-family="sans-serif" font-size="13" font-weight="bold">Catalogue des combinaisons de gabarits — mini-plans à l’échelle</text>',
        f'<text x="20" y="{catalog_title_y + 22}" font-family="sans-serif" font-size="11">Les identifiants C00001… permettent de repérer chaque carte ; survolez une carte pour afficher les empreintes et leurs quantités.</text>',
        f'<text x="20" y="{catalog_title_y + 42}" font-family="sans-serif" font-size="11">Les cartes sont triées par nombre total de gabarits puis par ordre du catalogue. Les espaces blancs dans une rangée sont intentionnels.</text>',
    ])
    card_scale = min((card_width - 20) / drawer_width, (card_height - 58) / drawer_depth)
    for index, combination in enumerate(combinations):
        column = index % card_columns
        row_index = index // card_columns
        x = 20 + column * (card_width + card_gap_x)
        y = cards_y + row_index * (card_height + card_gap_y)
        plan_x = (card_width - drawer_width * card_scale) / 2
        plan_y = 30
        item_count = combination["item_count"]
        noun = "gabarit" if item_count == 1 else "gabarits"
        parts.extend([
            f'<g id="combinaison-{index + 1:05d}" transform="translate({fmt(x)} {fmt(y)})">',
            f'<title>{escape(_combination_title(combination, gauges))}</title>',
            f'<rect x="0" y="0" width="{card_width}" height="{card_height}" rx="6" fill="#FFFFFF" stroke="#D5DDE5" stroke-width="1"/>',
            f'<text x="10" y="18" font-family="sans-serif" font-size="11" font-weight="bold">{combination["id"]} · {item_count} {noun}</text>',
            f'<use xlink:href="#tiroir" transform="translate({fmt(plan_x)} {fmt(plan_y)}) scale({fmt(card_scale)})"/>',
        ])
        for row in combination["rows"]:
            row_x = plan_x + float(row["x"]) * card_scale
            row_y = plan_y + float(row["y"]) * card_scale
            parts.append(
                f'<use xlink:href="#rangee-{row["pattern"]}" transform="translate({fmt(row_x)} {fmt(row_y)}) scale({fmt(card_scale)})"/>'
            )
        parts.extend([
            f'<text x="10" y="181" font-family="sans-serif" font-size="9">{fmt(combination["content_width"])} × {fmt(combination["content_depth"])} mm · marges {fmt(combination["global_margin_width"])} / {fmt(combination["global_margin_depth"])} mm</text>',
            '</g>',
        ])
    parts.append('</svg>')
    return "\n".join(parts) + "\n"
