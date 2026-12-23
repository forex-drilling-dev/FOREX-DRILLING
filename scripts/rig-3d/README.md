# Scène 3D de la LX6

Source du modèle affiché sur `/fleet` (`components/v3/RigExplorer.tsx`). Tout est généré par script, sans fichier `.blend` : les cotes viennent des élévations de la fiche Boart Longyear LX6 (DB525), la livrée et les détails des photos de chantier de décembre 2026.

| Fichier | Rôle |
|---|---|
| `decals.py` | Planche de marquages : logo, plaque LX6 redressée depuis la photo, pictogrammes, bandes |
| `kit.py` | Primitives de modélisation en millimètres |
| `rig.py` | La machine |
| `site_props.py` | Le chantier : sol, garde-corps, cuve, fût, tiges |
| `build.py` | Assemblage, cuisson des textures, export |
| `optimize.sh` | Compression pour le web (Draco et WebP), puis contrôle |
| `check.py` | Vérifie le GLB livré : moins de 5 Mo, arborescence, pivots |
| `preview.py` | Rendus de contrôle, aux mêmes angles que les photos |
| `photo_pose.py` | Position de l'appareil photo pour chaque fondu vers une photo du chantier (valeurs reportées dans `PHOTOS`, `rigScene.ts`) |

## Régénérer

Blender 5.3, `rsvg-convert`, Python 3 avec Pillow et NumPy. Depuis ce dossier, `T` étant un dossier temporaire :

```bash
python3 decals.py "<photo du poste de commande, plaque LX6 visible>.jpeg" "$T"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P build.py -- "$T" "$T/raw.glb" 2048
./optimize.sh "$T/raw.glb" ../../public/models/lx6.glb
```

## Pièces mobiles

Un nœud vide par pièce, origine sur l'axe réel, maillages dessous. Dans le repère glTF (y vers le haut) :

```
rig
├── chassis
│   └── beacon                 gyrophare
├── crawler_left, crawler_right     axe du barbotin
├── tilt_cylinder_barrels      articulation basse des vérins de mât
└── mast                       axe de relevage : rotation.z
    ├── tilt_cylinder_rods     articulation haute des vérins
    ├── rotary_head            axe de forage : position.y pour la course
    │   └── rod_string         tiges : rotation.y
    ├── cage                   moitié fixe
    │   └── cage_door          charnière : rotation.y, ouverte vers 80°
    ├── rod_clamps
    ├── chain_link_01 à 29     chaîne porte-câbles
    └── flag
site
├── ground
├── fence_red, fence_blue, water_tank, drum, rod_trestles     effacés près de la caméra
└── sandbags
```

Limites : les flexibles sont rigides, ceux qui relient le châssis au mât se détachent si le mât s'incline ; les vérins sont à orienter l'un vers l'autre ; les patins d'une chenille forment un seul maillage.

Les constantes `CHAIN` de `rig.py` et de `components/v3/rigScene.ts` doivent rester identiques : la chaîne porte-câbles est replacée dans le navigateur quand la tête descend.

## Photos superposées à la 3D

`rig-lx6-site.jpg` (vue d'ensemble) et `rig-lx6-cage.jpg` (cage) sont les photos du chantier, non recadrées. Sur celle de la cage, les logos du donneur d'ordre et les portraits affichés sur le compresseur sont masqués : refaire ce masquage si la photo est remplacée par un original en meilleure définition, puis relancer `photo_pose.py` avec les pixels de la nouvelle image.

## Séquence au défilement

`rigScene.ts` compte le temps en chapitres (0 introduction, 1 sur le chantier, 2 mât, 3 cage, 4 exploration libre). Les pistes `CAMERA`, `TRAVEL`, `BACKDROP` et `MODEL` en règlent le rythme ; `RigExplorer.tsx` y associe la position de chaque texte `data-chapter`. La photo est sous le canevas : le décor modélisé s'efface d'abord au profit du vrai chantier, puis la machine 3D au profit de la vraie. Pas de séquence si l'utilisateur demande moins d'animations ou sans WebGL.
