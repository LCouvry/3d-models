# Bacs indépendants pour tiroir IKEA BESTÅ 60 × 15 × 40 cm

## Principe

Cette bibliothèque contient des **bacs autonomes à composer librement**. Il n’y a ni plateau commun, ni grille fixe, ni cloison obligatoire : imprimez seulement les références dont vous avez besoin et juxtaposez-les pour créer vos propres zones de rangement.

## Cotes mesurées

Les dimensions IKEA de 600 × 400 × 150 mm sont externes. La configuration utilise les **dimensions intérieures mesurées** de **510 × 325 × 125 mm** (largeur × profondeur × hauteur).

Vérifiez encore la fermeture avec les objets en place et tenez compte des arrondis, vis et passages de câbles. Les contrôles du générateur portent sur chaque pièce séparément et sur l’agencement recommandé.

## Catalogue de bacs

| Référence / fichier STL | Dimensions externes L × P × H (mm) | Usage suggéré, modifiable |
|---|---:|---|
| `stl/bacs/bac_220x140_h40.stl` | 220 × 140 × 40 | Câbles plats, cartes, divers bas |
| `stl/bacs/bac_220x140_h60.stl` | 220 × 140 × 60 | Câbles USB enroulés, accessoires |
| `stl/bacs/bac_220x140_h90.stl` | 220 × 140 × 90 | Chargeurs et blocs volumineux |
| `stl/bacs/bac_220x70_h40.stl` | 220 × 70 × 40 | Câbles à plat, télécommandes |
| `stl/bacs/bac_220x70_h60.stl` | 220 × 70 × 60 | Accessoires longs |
| `stl/bacs/bac_140x140_h40.stl` | 140 × 140 × 40 | Cartes et petits objets |
| `stl/bacs/bac_140x140_h60.stl` | 140 × 140 × 60 | Divers |
| `stl/bacs/bac_140x140_h80.stl` | 140 × 140 × 80 | Chargeurs compacts, objets hauts |
| `stl/bacs/bac_120x140_h40.stl` | 120 × 140 × 40 | Cartes à plat, clés |
| `stl/bacs/bac_120x140_h60.stl` | 120 × 140 × 60 | Piles et petits accessoires |
| `stl/bacs/bac_120x70_h40.stl` | 120 × 70 × 40 | Piles AA/AAA couchées, clés |
| `stl/bacs/bac_120x70_h60.stl` | 120 × 70 × 60 | Petits chargeurs, divers |
| `stl/bacs/bac_70x70_h35.stl` | 70 × 70 × 35 | Piles bouton, petits objets |
| `stl/bacs/bac_70x70_h50.stl` | 70 × 70 × 50 | Clés, adaptateurs, vrac |
| `stl/bacs/bac_220x160_h60.stl` | 220 × 160 × 60 | Câbles USB — agencement ajusté |
| `stl/bacs/bac_140x160_h60.stl` | 140 × 160 × 60 | Piles — agencement ajusté |
| `stl/bacs/bac_143x160_h40.stl` | 143 × 160 × 40 | Cartes et clés — agencement ajusté |
| `stl/bacs/bac_220x161_h90.stl` | 220 × 161 × 90 | Chargeurs — agencement ajusté |
| `stl/bacs/bac_140x161_h80.stl` | 140 × 161 × 80 | Divers A — agencement ajusté |
| `stl/bacs/bac_143x161_h60.stl` | 143 × 161 × 60 | Divers B — agencement ajusté |

## Version 2 avec fond intérieur en TPU

Les 20 bacs sont aussi disponibles avec un insert TPU **uniquement dans le fond intérieur**, sans gabarit, dans [`v2_tpu/README.md`](v2_tpu/README.md). Les surfaces extérieures restent rigides et leurs dimensions sont inchangées.

Les usages sont seulement des suggestions. Les bacs de 120 × 140 mm ou plus grands conviennent aux cartes standard couchées ; les plus petits formats sont plutôt destinés aux clés, piles et petits accessoires.

## Agencement recommandé

### Plan coté et implantation

Le plan [`agencement.svg`](agencement.svg) place **6 bacs indépendants** dans le tiroir. Le contenu occupe **507 × 323 mm**, jeux inclus, et est centré.

- **Largeur** : marge globale de **3 mm**, soit **1.5 mm par côté**.
- **Profondeur** : marge globale de **2 mm**, soit **1 mm par côté**.
- **Jeu entre les bacs** : **2 mm**. Les hauteurs ne sont pas modifiées.

| Rangée | Colonne 1 | Colonne 2 | Colonne 3 |
|---|---|---|---|
| Arrière — 160 mm | `bac_220x160_h60`<br>220 × 160 × 60 mm<br>Câbles USB — agencement ajusté | `bac_140x160_h60`<br>140 × 160 × 60 mm<br>Piles — agencement ajusté | `bac_143x160_h40`<br>143 × 160 × 40 mm<br>Cartes et clés — agencement ajusté |
| Avant — 161 mm | `bac_220x161_h90`<br>220 × 161 × 90 mm<br>Chargeurs — agencement ajusté | `bac_140x161_h80`<br>140 × 161 × 80 mm<br>Divers A — agencement ajusté | `bac_143x161_h60`<br>143 × 161 × 60 mm<br>Divers B — agencement ajusté |

## Composer une autre composition

Pour toute autre composition, prévoyez au moins **1 mm par côté** entre les bacs et les parois, et **2 mm** entre deux bacs. Additionnez les largeurs, les espaces intermédiaires et les deux marges. Pour la profondeur, additionnez les profondeurs des rangées et les espaces, en tenant compte des obstacles réels.

Utilisez des patins antidérapants ou du velcro sous les bacs si le tiroir coulisse brutalement. Ne coincez pas les câbles sous les bacs et vérifiez que les chargeurs ne dépassent pas la hauteur utile.

## Gabarits d’empreinte

- `stl/gabarits/gabarit_220x161.stl` : contour de 220 × 161 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_220x160.stl` : contour de 220 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_220x140.stl` : contour de 220 × 140 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_220x70.stl` : contour de 220 × 70 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_143x161.stl` : contour de 143 × 161 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_143x160.stl` : contour de 143 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_140x161.stl` : contour de 140 × 161 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_140x160.stl` : contour de 140 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_140x140.stl` : contour de 140 × 140 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_120x140.stl` : contour de 120 × 140 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_120x70.stl` : contour de 120 × 70 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_70x70.stl` : contour de 70 × 70 mm, hauteur 3 mm.

Imprimez uniquement les gabarits correspondant à votre future composition. Ils permettent de tester l’encombrement au sol avec peu de matière ; ils ne contrôlent ni la hauteur ni les obstacles internes.

## Impression Snapmaker U1

- Importez chaque STL séparément dans Snapmaker OrcaSlicer, en millimètres. Le volume configuré est de 270 × 270 × 270 mm.
- Placez les bacs ouverture vers le haut, sans supports. Couche de 0,20 mm, 3 à 4 périmètres, remplissage de 15 à 20 %.
- Le générateur vérifie chaque pièce avec une jupe de 5 mm ; vérifiez aussi l’aperçu du slicer.
- PLA suffit pour un usage léger ; PETG est conseillé pour les bacs à chargeurs ou soumis à des chocs.
- Imprimez d’abord un gabarit, un petit bac et un grand bac, puis validez l’ajustage avant d’imprimer les autres.

## Personnaliser la bibliothèque

Ajoutez, retirez ou modifiez les entrées de `bins` dans `config.json`. Les dimensions sont en millimètres et chaque `id` doit être unique. Lancez ensuite :

```bash
python3 generate.py --config config.json --out .
```

Le script utilise uniquement la bibliothèque standard Python et le fichier local `mesh_utils.py`. Il régénère les STL, `besta_organizer.scad`, le catalogue SVG et les rapports. Dans le source OpenSCAD, changez la variable `part` pour sélectionner une référence avant l’export.

## Contrôle effectué

Les 32 maillages ont été vérifiés : arêtes partagées par deux triangles, orientation cohérente, une seule composante connexe et volume positif. Le détail est dans `validation.json`. Ce contrôle géométrique ne remplace ni une impression d’essai ni une vérification de la fermeture du tiroir.
