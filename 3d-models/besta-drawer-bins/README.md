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
| `stl/bacs/bac_220x160_h90.stl` | 220 × 160 × 90 | Chargeurs — agencement ajusté |
| `stl/bacs/bac_140x160_h80.stl` | 140 × 160 × 80 | Divers A — agencement ajusté |
| `stl/bacs/bac_143x160_h60.stl` | 143 × 160 × 60 | Divers B — agencement ajusté |

## Version TPU avec fond intérieur en TPU

Les 20 bacs sont aussi disponibles avec un insert TPU **uniquement dans le fond intérieur**, sans gabarit, dans [`TPU/README.md`](TPU/README.md). Chaque bac a un **fichier 3MF multimatériau dans `TPU/`, contenant le corps et le fond dans le même fichier**, sans STL TPU conservé. Les surfaces extérieures restent rigides et leurs dimensions sont inchangées.

Les usages sont seulement des suggestions. Les bacs de 120 × 140 mm ou plus grands conviennent aux cartes standard couchées ; les plus petits formats sont plutôt destinés aux clés, piles et petits accessoires.

## Agencement recommandé

### Plan coté et implantation

Le plan [`agencement.svg`](agencement.svg) place **6 bacs indépendants** dans le tiroir. Le contenu occupe **507 × 322 mm**, jeux inclus, et est centré.

- **Largeur** : marge globale de **3 mm**, soit **1.5 mm par côté**.
- **Profondeur** : marge globale de **3 mm**, soit **1.5 mm par côté**.
- **Jeu entre les bacs** : **2 mm**. Les hauteurs ne sont pas modifiées.

| Rangée | Colonne 1 | Colonne 2 | Colonne 3 |
|---|---|---|---|
| Arrière — 160 mm | `bac_220x160_h60`<br>220 × 160 × 60 mm<br>Câbles USB — agencement ajusté | `bac_140x160_h60`<br>140 × 160 × 60 mm<br>Piles — agencement ajusté | `bac_143x160_h40`<br>143 × 160 × 40 mm<br>Cartes et clés — agencement ajusté |
| Avant — 160 mm | `bac_220x160_h90`<br>220 × 160 × 90 mm<br>Chargeurs — agencement ajusté | `bac_140x160_h80`<br>140 × 160 × 80 mm<br>Divers A — agencement ajusté | `bac_143x160_h60`<br>143 × 160 × 60 mm<br>Divers B — agencement ajusté |

### Catalogue de combinaisons de gabarits

Le SVG contient aussi **18810 combinaisons de gabarits avec répétition**, avec un mini-plan par multi-ensemble et une légende reliant les codes `01`–`09` aux empreintes. Les hauteurs sont ignorées. Survolez une carte pour afficher les gabarits et leurs quantités.

L’énumération utilise les règles suivantes :

- chaque combinaison est un **multi-ensemble non vide de gabarits** : plusieurs exemplaires d’une même empreinte sont autorisés, sans tenir compte des hauteurs ;
- les gabarits sont placés en **rangées horizontales, sans rotation** ; la profondeur d’une rangée est la plus grande profondeur de ses gabarits et les rangées sont centrées horizontalement ;
- le contenu est centré et respecte le dégagement de **1 mm par côté** aux parois, soit une marge globale minimale de **2 mm**, sans marge maximale, avec **2 mm** entre les gabarits et entre les rangées ;
- une seule **implantation canonique** est affichée par multi-ensemble : les permutations et les autres implantations des mêmes quantités de gabarits ne sont pas dupliquées.

Répartition par nombre total d’exemplaires : 1 gabarit : 9, 2 gabarits : 45, 3 gabarits : 165, 4 gabarits : 495, 5 gabarits : 1197, 6 gabarits : 2207, 7 gabarits : 2491, 8 gabarits : 2224, 9 gabarits : 1861, 10 gabarits : 1704, 11 gabarits : 1555, 12 gabarits : 1351, 13 gabarits : 1125, 14 gabarits : 853, 15 gabarits : 593, 16 gabarits : 391, 17 gabarits : 228, 18 gabarits : 124, 19 gabarits : 63, 20 gabarits : 39, 21 gabarits : 26, 22 gabarits : 22, 23 gabarits : 15, 24 gabarits : 12, 25 gabarits : 7, 26 gabarits : 5, 27 gabarits : 2, 28 gabarits : 1. Tous les multi-ensembles non vides qui admettent au moins une implantation respectant ces dégagements sont inclus ; ceux qui ne rentrent pas dans le tiroir sont exclus. Ce document long est prévu pour être parcouru avec le défilement et le zoom du visualiseur SVG.

## Composer une autre composition

Pour toute autre composition, prévoyez au moins **1 mm par côté** entre les bacs et les parois, et **2 mm** entre deux bacs. Additionnez les largeurs, les espaces intermédiaires et les deux marges. Pour la profondeur, additionnez les profondeurs des rangées et les espaces, en tenant compte des obstacles réels.

Utilisez des patins antidérapants ou du velcro sous les bacs si le tiroir coulisse brutalement. Ne coincez pas les câbles sous les bacs et vérifiez que les chargeurs ne dépassent pas la hauteur utile.

## Gabarits d’empreinte

- `stl/gabarits/gabarit_220x160.stl` : contour de 220 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_220x140.stl` : contour de 220 × 140 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_220x70.stl` : contour de 220 × 70 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_143x160.stl` : contour de 143 × 160 mm, hauteur 3 mm.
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

Le script utilise uniquement la bibliothèque standard Python et les fichiers locaux `mesh_utils.py` et `layout_combinations.py`. Il régénère les STL, `besta_organizer.scad`, les SVG et les rapports. Dans le source OpenSCAD, changez la variable `part` pour sélectionner une référence avant l’export.

La section `combination_catalog` de `config.json` active l’énumération des combinaisons de gabarits en rangées, avec répétition et sans tenir compte des hauteurs. Elle est exponentielle avec le nombre d’empreintes : mettez `enabled` à `false` pour retrouver uniquement le plan recommandé. Les combinaisons utilisent les dégagements de `composition`, sans imposer de marge globale maximale.

## Contrôle effectué

Les 29 maillages ont été vérifiés : arêtes partagées par deux triangles, orientation cohérente, une seule composante connexe et volume positif. Le détail est dans `validation.json`. Ce contrôle géométrique ne remplace ni une impression d’essai ni une vérification de la fermeture du tiroir.
