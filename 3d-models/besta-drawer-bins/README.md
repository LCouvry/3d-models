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
| `stl/bacs/bac_109x160_h60.stl` | 109 × 160 × 60 | Câbles USB — moitié de bac_220x160_h60, jeu de 2 mm compensé |
| `stl/bacs/bac_109x160_h90.stl` | 109 × 160 × 90 | Chargeurs — moitié de bac_220x160_h90, jeu de 2 mm compensé |
| `stl/bacs/bac_70p5x160_h40.stl` | 70.5 × 160 × 40 | Cartes et clés — moitié de bac_143x160_h40, jeu de 2 mm compensé |
| `stl/bacs/bac_70p5x160_h60.stl` | 70.5 × 160 × 60 | Divers B — moitié de bac_143x160_h60, jeu de 2 mm compensé |
| `stl/bacs/bac_69x160_h60.stl` | 69 × 160 × 60 | Piles — moitié de bac_140x160_h60, jeu de 2 mm compensé |
| `stl/bacs/bac_69x160_h80.stl` | 69 × 160 × 80 | Divers A — moitié de bac_140x160_h80, jeu de 2 mm compensé |

## Version TPU avec fond intérieur en TPU

Les 26 bacs sont aussi disponibles avec un insert TPU **uniquement dans le fond intérieur**, sans gabarit, dans [`TPU/README.md`](TPU/README.md). Chaque bac a un **fichier 3MF multimatériau dans `TPU/`, contenant le corps et le fond dans le même fichier**, sans STL TPU conservé. Les surfaces extérieures restent rigides et leurs dimensions sont inchangées.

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

### Remplissage exact du tiroir

Le SVG contient **10 combinaisons de gabarits** qui remplissent complètement le tiroir, avec répétition des empreintes et hauteurs ignorées.

- `C00001` : **2 × gabarit_220x160**, **2 × gabarit_143x160**, **2 × gabarit_140x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00002` : **1 × gabarit_220x160**, **2 × gabarit_143x160**, **2 × gabarit_140x160**, **2 × gabarit_109x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00003` : **2 × gabarit_220x160**, **1 × gabarit_143x160**, **2 × gabarit_140x160**, **2 × gabarit_70p5x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00004` : **2 × gabarit_220x160**, **2 × gabarit_143x160**, **1 × gabarit_140x160**, **2 × gabarit_69x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00005` : **2 × gabarit_143x160**, **2 × gabarit_140x160**, **4 × gabarit_109x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00006` : **1 × gabarit_220x160**, **1 × gabarit_143x160**, **2 × gabarit_140x160**, **2 × gabarit_109x160**, **2 × gabarit_70p5x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00007` : **1 × gabarit_220x160**, **2 × gabarit_143x160**, **1 × gabarit_140x160**, **2 × gabarit_109x160**, **2 × gabarit_69x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00008` : **2 × gabarit_220x160**, **2 × gabarit_140x160**, **4 × gabarit_70p5x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00009` : **2 × gabarit_220x160**, **1 × gabarit_143x160**, **1 × gabarit_140x160**, **2 × gabarit_70p5x160**, **2 × gabarit_69x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.
- `C00010` : **2 × gabarit_220x160**, **2 × gabarit_143x160**, **4 × gabarit_69x160** ; contenu **507 × 322 mm**, marges globales **3 / 3 mm**.

Le filtre impose :

- **6 à 8 gabarits** par combinaison ;
- un **pavage exact des empreintes rectangulaires** : chaque rangée occupe toute la largeur du contenu et chaque gabarit occupe toute la profondeur de sa rangée ;
- une marge globale de **2 à 3 mm** en largeur et en profondeur, avec **2 mm** entre les gabarits et les rangées ;
- aucun vide interne hors jeux configurés ; les **arrondis** ne sont pas comptés comme des vides ;
- une implantation canonique par multi-ensemble, sans doubler les permutations.

Répartition par nombre total d’exemplaires : 6 gabarits : 1, 7 gabarits : 3, 8 gabarits : 6.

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
- `stl/gabarits/gabarit_109x160.stl` : contour de 109 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_70p5x160.stl` : contour de 70.5 × 160 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_70x70.stl` : contour de 70 × 70 mm, hauteur 3 mm.
- `stl/gabarits/gabarit_69x160.stl` : contour de 69 × 160 mm, hauteur 3 mm.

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

La section `combination_catalog` de `config.json` active l’énumération des combinaisons de gabarits en rangées, avec répétition et sans tenir compte des hauteurs. Le mode `exact_no_void` ne conserve que les pavages exacts ; `any_fit` conserve toutes les combinaisons qui rentrent dans les limites configurées. `enabled` à `false` rétablit uniquement le plan recommandé. Les dégagements viennent de `composition`, `max_global_margin` borne le mode exact et `min_items`/`max_items` bornent le nombre de gabarits par combinaison.

## Contrôle effectué

Les 38 maillages ont été vérifiés : arêtes partagées par deux triangles, orientation cohérente, une seule composante connexe et volume positif. Le détail est dans `validation.json`. Ce contrôle géométrique ne remplace ni une impression d’essai ni une vérification de la fermeture du tiroir.
