# Bacs TPU — fond intérieur en TPU

Cette version reprend les **26 bacs indépendants** de la première version, **sans aucun gabarit**. Le TPU est uniquement un **insert dans le fond intérieur** : le dessous et les parois extérieures restent en matériau rigide et leurs dimensions extérieures sont inchangées.

Pour une imprimante multimatériau, le livrable principal est **un fichier 3MF par bac** contenant le corps et le fond dans le même fichier, avec deux objets alignés et deux groupes de couleur distincts. Les fichiers sont placés directement dans **`TPU/`**, au même niveau que **`stl/`** pour la version normale. Aucun STL TPU n’est généré ou conservé.

## Cotes de l’insert et du logement

- **Fond rigide conservé sous le logement** : 2.4 mm.
- **Insert TPU** : 1.6 mm d’épaisseur, de `z = 2.4` à `z = 4` mm.
- **Lèvre rigide autour du logement** : 0.8 mm par côté.
- **Jeu de montage** : 0.25 mm par côté, soit 0.5 mm au total en largeur et en profondeur.
- **Fond intérieur fini** : `z = 4` mm au lieu de `z = 2.4` mm dans la version 1. La hauteur utile intérieure est donc réduite de **1.6 mm** ; la hauteur extérieure ne change pas.
- L’insert affleure le fond intérieur fini. Le logement et le jeu sont prévus pour permettre un insert amovible ; faites un essai d’ajustage avant de lancer la série.

## Fichiers par bac

Chaque bac possède **un fichier 3MF multimatériau autonome directement dans `TPU/`** :

- `<reference>.3mf` : fichier à importer pour l’impression multimatériau ;
- il contient les objets alignés `<reference>_corps_rigide` et `<reference>_fond_interieur_tpu`, avec deux groupes de couleur séparés ;
- aucun STL TPU n’est généré ou conservé.

| Référence | Fichier 3MF principal | Dimensions externes L × P × H (mm) |
|---|---|---:|
| `bac_220x140_h40` | `bac_220x140_h40.3mf` | 220 × 140 × 40 |
| `bac_220x140_h60` | `bac_220x140_h60.3mf` | 220 × 140 × 60 |
| `bac_220x140_h90` | `bac_220x140_h90.3mf` | 220 × 140 × 90 |
| `bac_220x70_h40` | `bac_220x70_h40.3mf` | 220 × 70 × 40 |
| `bac_220x70_h60` | `bac_220x70_h60.3mf` | 220 × 70 × 60 |
| `bac_140x140_h40` | `bac_140x140_h40.3mf` | 140 × 140 × 40 |
| `bac_140x140_h60` | `bac_140x140_h60.3mf` | 140 × 140 × 60 |
| `bac_140x140_h80` | `bac_140x140_h80.3mf` | 140 × 140 × 80 |
| `bac_120x140_h40` | `bac_120x140_h40.3mf` | 120 × 140 × 40 |
| `bac_120x140_h60` | `bac_120x140_h60.3mf` | 120 × 140 × 60 |
| `bac_120x70_h40` | `bac_120x70_h40.3mf` | 120 × 70 × 40 |
| `bac_120x70_h60` | `bac_120x70_h60.3mf` | 120 × 70 × 60 |
| `bac_70x70_h35` | `bac_70x70_h35.3mf` | 70 × 70 × 35 |
| `bac_70x70_h50` | `bac_70x70_h50.3mf` | 70 × 70 × 50 |
| `bac_220x160_h60` | `bac_220x160_h60.3mf` | 220 × 160 × 60 |
| `bac_140x160_h60` | `bac_140x160_h60.3mf` | 140 × 160 × 60 |
| `bac_143x160_h40` | `bac_143x160_h40.3mf` | 143 × 160 × 40 |
| `bac_220x160_h90` | `bac_220x160_h90.3mf` | 220 × 160 × 90 |
| `bac_140x160_h80` | `bac_140x160_h80.3mf` | 140 × 160 × 80 |
| `bac_143x160_h60` | `bac_143x160_h60.3mf` | 143 × 160 × 60 |
| `bac_109x160_h60` | `bac_109x160_h60.3mf` | 109 × 160 × 60 |
| `bac_109x160_h90` | `bac_109x160_h90.3mf` | 109 × 160 × 90 |
| `bac_70p5x160_h40` | `bac_70p5x160_h40.3mf` | 70.5 × 160 × 40 |
| `bac_70p5x160_h60` | `bac_70p5x160_h60.3mf` | 70.5 × 160 × 60 |
| `bac_69x160_h60` | `bac_69x160_h60.3mf` | 69 × 160 × 60 |
| `bac_69x160_h80` | `bac_69x160_h80.3mf` | 69 × 160 × 80 |

Le catalogue détaillé, avec les cotes de chaque logement et de chaque insert, est dans [`catalog.json`](catalog.json).

## Imprimer les deux matières ensemble

1. Dans Snapmaker Orca, utilisez **File → Import → Import 3MF/STL…** et sélectionnez **un seul** fichier `TPU/<reference>.3mf`. N’utilisez pas **Open Project** : ce fichier générique ne contient pas les profils imprimante et processus de votre U1.
2. Le fichier contient déjà les deux objets `*_corps_rigide` et `*_fond_interieur_tpu` dans le même build, alignés sur le plateau. Ne les séparez pas et ne les réorganisez pas indépendamment.
3. Dans la liste des objets, vérifiez que les deux parties sont présentes et que deux filaments sont affectés. Les groupes de couleur bleu/orange distinguent le corps et le fond ; selon la version d’Orca, réaffectez manuellement le filament rigide au corps et le TPU au fond si nécessaire. Vérifiez aussi que les têtes et les filaments physiquement chargés correspondent aux affectations logicielles.
4. Contrôlez l’aperçu couche par couche : le TPU doit apparaître **uniquement dans l’insert intérieur**, entre `z = 2.4` et `z = 4` mm, jamais sur le dessous ou les parois extérieures.

L’adhésion entre un matériau rigide et le TPU peut être plus faible que l’adhésion entre deux matériaux rigides. Le logement assure ici le maintien mécanique de l’insert ; ne comptez pas uniquement sur une soudure chimique. Le comportement de l’import et des interfaces dans Orca doit être vérifié sur un petit bac avant la série.

## Réglages TPU pour le Snapmaker U1

- Utilisez un TPU **90A Shore ou plus dur** compatible avec l’U1 ; le 95A est généralement plus facile à imprimer que le 90A, plus souple.
- Séchez et conservez le TPU dans un contenant fermé avec dessiccant. Suivez les profils Snapmaker à jour et les recommandations de chargement manuel pour les TPU souples.
- Désactivez la calibration dynamique de débit (**Dynamic Flow Calibration**) pour le TPU si elle est proposée.
- Commencez par un petit insert et vérifiez l’adhésion, le jeu et le retrait du bac avant d’imprimer les 26 formats.

## Agencement dans le tiroir

Le plan [`agencement.svg`](agencement.svg) utilise les mêmes empreintes et les mêmes alternatives que la version normale. Les hauteurs sont ignorées dans les combinaisons ; choisissez ensuite les références 3MF correspondant aux hauteurs souhaitées.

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

Le plan recommandé conserve son implantation : contenu de **507 × 322 mm**, marge globale de **3 mm en largeur** et **3 mm en profondeur**.

## Régénérer cette version

Depuis le dossier `3d-models/besta-drawer-bins` :

```bash
python3 generate_tpu.py --config config.json --out TPU
```

Le script réutilise le catalogue, les gabarits et l’agencement de `config.json`. Il génère **26 fichiers 3MF directement dans `TPU/`**, sans STL TPU et sans gabarit, ainsi que le SVG des alternatives. L’écriture et la réouverture des archives sont assurées par `three_mf_utils.py` et `layout_combinations.py`, uniquement avec la bibliothèque standard Python.

## Contrôle effectué

Les **52 maillages sources** (26 corps et 26 inserts) sont contrôlés : arêtes partagées, orientation cohérente, une seule composante connexe et volume positif. Les **26 fichiers 3MF** sont également vérifiés : deux objets et deux build items par fichier, groupes de couleur distincts, coordonnées alignées et dimensions conformes. Les contrôles vérifient aussi les dimensions extérieures inchangées, le jeu de l’insert et son affleurement au fond intérieur. Le détail est dans [`validation.json`](validation.json).

Ces contrôles sont géométriques et structurels : **aucune impression physique ni aucun import 3MF dans Snapmaker Orca n’a été réalisé**. Validez un petit bac, l’affectation des deux filaments, l’insert et la fermeture du tiroir avant de lancer toute la série.
