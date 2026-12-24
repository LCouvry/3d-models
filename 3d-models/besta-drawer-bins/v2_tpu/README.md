# Version 2 — fond intérieur en TPU

Cette version reprend les **20 bacs indépendants** de la première version, **sans aucun gabarit**. Le TPU est uniquement un **insert dans le fond intérieur** : le dessous et les parois extérieures restent en matériau rigide et leurs dimensions extérieures sont inchangées.

Pour une imprimante multimatériau, le livrable principal est **un fichier 3MF par bac** contenant le corps et le fond dans le même fichier, avec deux objets alignés et deux groupes de couleur distincts.

## Cotes de l’insert et du logement

- **Fond rigide conservé sous le logement** : 2.4 mm.
- **Insert TPU** : 1.6 mm d’épaisseur, de `z = 2.4` à `z = 4` mm.
- **Lèvre rigide autour du logement** : 0.8 mm par côté.
- **Jeu de montage** : 0.25 mm par côté, soit 0.5 mm au total en largeur et en profondeur.
- **Fond intérieur fini** : `z = 4` mm au lieu de `z = 2.4` mm dans la version 1. La hauteur utile intérieure est donc réduite de **1.6 mm** ; la hauteur extérieure ne change pas.
- L’insert affleure le fond intérieur fini. Le logement et le jeu sont prévus pour permettre un insert amovible ; faites un essai d’ajustage avant de lancer la série.

## Fichiers par bac

Chaque bac possède **un fichier 3MF multimatériau autonome** :

- `3mf/<reference>.3mf` : fichier à importer pour l’impression multimatériau ;
- il contient les objets alignés `<reference>_corps_rigide` et `<reference>_fond_interieur_tpu`, avec deux groupes de couleur séparés ;
- les paires `stl/<reference>_corps.stl` et `stl/<reference>_fond_tpu.stl` sont conservées uniquement comme fichiers de secours pour une impression séparée.

| Référence | Fichier 3MF principal | Dimensions externes L × P × H (mm) |
|---|---|---:|
| `bac_220x140_h40` | `3mf/bac_220x140_h40.3mf` | 220 × 140 × 40 |
| `bac_220x140_h60` | `3mf/bac_220x140_h60.3mf` | 220 × 140 × 60 |
| `bac_220x140_h90` | `3mf/bac_220x140_h90.3mf` | 220 × 140 × 90 |
| `bac_220x70_h40` | `3mf/bac_220x70_h40.3mf` | 220 × 70 × 40 |
| `bac_220x70_h60` | `3mf/bac_220x70_h60.3mf` | 220 × 70 × 60 |
| `bac_140x140_h40` | `3mf/bac_140x140_h40.3mf` | 140 × 140 × 40 |
| `bac_140x140_h60` | `3mf/bac_140x140_h60.3mf` | 140 × 140 × 60 |
| `bac_140x140_h80` | `3mf/bac_140x140_h80.3mf` | 140 × 140 × 80 |
| `bac_120x140_h40` | `3mf/bac_120x140_h40.3mf` | 120 × 140 × 40 |
| `bac_120x140_h60` | `3mf/bac_120x140_h60.3mf` | 120 × 140 × 60 |
| `bac_120x70_h40` | `3mf/bac_120x70_h40.3mf` | 120 × 70 × 40 |
| `bac_120x70_h60` | `3mf/bac_120x70_h60.3mf` | 120 × 70 × 60 |
| `bac_70x70_h35` | `3mf/bac_70x70_h35.3mf` | 70 × 70 × 35 |
| `bac_70x70_h50` | `3mf/bac_70x70_h50.3mf` | 70 × 70 × 50 |
| `bac_220x160_h60` | `3mf/bac_220x160_h60.3mf` | 220 × 160 × 60 |
| `bac_140x160_h60` | `3mf/bac_140x160_h60.3mf` | 140 × 160 × 60 |
| `bac_143x160_h40` | `3mf/bac_143x160_h40.3mf` | 143 × 160 × 40 |
| `bac_220x160_h90` | `3mf/bac_220x160_h90.3mf` | 220 × 160 × 90 |
| `bac_140x160_h80` | `3mf/bac_140x160_h80.3mf` | 140 × 160 × 80 |
| `bac_143x160_h60` | `3mf/bac_143x160_h60.3mf` | 143 × 160 × 60 |

Le catalogue détaillé, avec les cotes de chaque logement et de chaque insert, est dans [`catalog.json`](catalog.json).

## Imprimer les deux matières ensemble

1. Dans Snapmaker Orca, utilisez **File → Import → Import 3MF/STL…** et sélectionnez **un seul** fichier `3mf/<reference>.3mf`. N’utilisez pas **Open Project** : ce fichier générique ne contient pas les profils imprimante et processus de votre U1.
2. Le fichier contient déjà les deux objets `*_corps_rigide` et `*_fond_interieur_tpu` dans le même build, alignés sur le plateau. Ne les séparez pas et ne les réorganisez pas indépendamment.
3. Dans la liste des objets, vérifiez que les deux parties sont présentes et que deux filaments sont affectés. Les groupes de couleur bleu/orange distinguent le corps et le fond ; selon la version d’Orca, réaffectez manuellement le filament rigide au corps et le TPU au fond si nécessaire. Vérifiez aussi que les têtes et les filaments physiquement chargés correspondent aux affectations logicielles.
4. Contrôlez l’aperçu couche par couche : le TPU doit apparaître **uniquement dans l’insert intérieur**, entre `z = 2.4` et `z = 4` mm, jamais sur le dessous ou les parois extérieures.

L’adhésion entre un matériau rigide et le TPU peut être plus faible que l’adhésion entre deux matériaux rigides. Le logement assure ici le maintien mécanique de l’insert ; ne comptez pas uniquement sur une soudure chimique. Le comportement de l’import et des interfaces dans Orca doit être vérifié sur un petit bac avant la série.

## Fichiers STL de secours — impression séparée

Les paires de `stl/` ne sont pas le workflow multimatériau principal. Pour un essai séparé, imprimez le corps en PLA ou PETG et l’insert en TPU séparément, puis placez l’insert dans son logement. Comme le STL de l’insert est aligné à `z = 2.4` mm pour l’assemblage, utilisez **Drop to bed / Poser sur le plateau** pour l’impression séparée afin de le ramener à `z = 0` ; ne conservez pas ce décalage lors d’une impression seule. Cette méthode évite les changements de filament et permet de vérifier le jeu de montage. Si l’insert doit être immobilisé durablement, utilisez uniquement un adhésif compatible avec le TPU et le matériau du corps, après un essai sur une chute.

## Réglages TPU pour le Snapmaker U1

- Utilisez un TPU **90A Shore ou plus dur** compatible avec l’U1 ; le 95A est généralement plus facile à imprimer que le 90A, plus souple.
- Séchez et conservez le TPU dans un contenant fermé avec dessiccant. Suivez les profils Snapmaker à jour et les recommandations de chargement manuel pour les TPU souples.
- Désactivez la calibration dynamique de débit (**Dynamic Flow Calibration**) pour le TPU si elle est proposée.
- Commencez par un petit insert et vérifiez l’adhésion, le jeu et le retrait du bac avant d’imprimer les 20 formats.

## Agencement dans le tiroir

Le plan [`agencement.svg`](agencement.svg) conserve exactement l’implantation de la version 1 : contenu de **507 × 322 mm**, marge globale de **3 mm en largeur** et **3 mm en profondeur**.

## Régénérer cette version

Depuis le dossier `3d-models/besta-drawer-bins` :

```bash
python3 generate_tpu.py --config config.json --out v2_tpu
```

Le script réutilise le catalogue et l’agencement de `config.json`. Il génère **20 fichiers 3MF principaux** et conserve les 40 STL séparés de secours. Il ne génère **aucun fichier de gabarit**. L’écriture et la réouverture des archives sont assurées par `three_mf_utils.py`, uniquement avec la bibliothèque standard Python.

## Contrôle effectué

Les **40 maillages sources** (20 corps et 20 inserts) sont contrôlés : arêtes partagées, orientation cohérente, une seule composante connexe et volume positif. Les **20 fichiers 3MF** sont également vérifiés : deux objets et deux build items par fichier, groupes de couleur distincts, coordonnées alignées et dimensions conformes. Les contrôles vérifient aussi les dimensions extérieures inchangées, le jeu de l’insert et son affleurement au fond intérieur. Le détail est dans [`validation.json`](validation.json).

Ces contrôles sont géométriques et structurels : **aucune impression physique ni aucun import 3MF dans Snapmaker Orca n’a été réalisé**. Validez un petit bac, l’affectation des deux filaments, l’insert et la fermeture du tiroir avant de lancer toute la série.
