# OpenBOR-Durango

**Français** · [English](#english)

<img src="docs/menu.png" alt="Menu d'OpenBOR sur Xbox One" width="640">

## Français

**OpenBOR-Durango** (appelée « OpenBOR » sur la console) fait tourner [OpenBOR](https://github.com/DCurrent/openbor), le moteur libre de jeux de baston à défilement (beat'em up), sur une **Xbox One en mode développeur**.
À notre connaissance, c'est le premier portage d'OpenBOR en appli moderne (UWP) pour Xbox One. Un projet [PapaGeekLab](https://papageeklab.com), de la même famille qu'[OpenBOR-Orbis](https://github.com/PapaGeekLab/OpenBOR-Orbis) (PS4).

- Plein écran 1920x1080, son, manette Xbox réglée d'office.
- Menu d'OpenBOR pour choisir son module (.pak).
- Lit aussi les anciens modules dont les images sont en .gif, .pcx ou .bmp.
- **Aucun jeu n'est fourni.** Il faut ses propres modules .pak.
- **Mode développeur obligatoire** (le mode officiel de Microsoft, pas de modification de la console). Testé sur Xbox One S.

### Installation

1. Mettre la Xbox en **mode développeur** (appli « Xbox Dev Mode » du Microsoft Store) et activer le **Device Portal** dans Dev Home.
2. Télécharger `OpenBOR_X.Y.Z.0_x64.msix` et `Microsoft.VCLibs.x64.14.00.appx` (page [Releases](https://github.com/PapaGeekLab/OpenBOR-Durango/releases)).
3. Dans le Device Portal (`https://<adresse-de-la-xbox>:11443`), onglet **Home → My games & apps → Add** : choisir le `.msix`, puis ajouter le `.appx` comme dépendance, et installer.
   Ou, depuis un PC Windows : `powershell -File installer-xbox.ps1 -Xbox <adresse-de-la-xbox>` (le script cherche le paquet dans `build\paquets`).
4. Dans Dev Home, sélectionner **OpenBOR**, bouton Affichage → **Afficher les détails** → type d'application **Game** (environ 5 Go de mémoire au lieu de 1 Go).
5. Lancer OpenBOR une première fois : il crée ses dossiers et affiche « No modules In Paks Folder! ».
6. Envoyer vos modules `.pak` dans le dossier **`LocalState\Paks`** de l'appli (Device Portal → **File explorer** → LocalAppData → OpenBOR → LocalState → Paks → Upload), puis relancer.

Avec un seul module, OpenBOR le lance directement. À partir de deux, il affiche le menu pour choisir.

| Dossier (dans LocalState) | Contenu |
|---|---|
| `Paks\` | vos modules `.pak` |
| `Saves\` | sauvegardes et réglages des modules |
| `Logs\` | journaux d'OpenBOR (`OpenBorLog.txt`, `durango.txt`) |
| `ScreenShots\` | captures d'écran |

### Boutons

Menu des modules (les lettres affichées en bas de l'écran sont celles du clavier) :

| Bouton | Action |
|---|---|
| X ou Menu | lancer le module |
| Haut / Bas (croix ou stick gauche) | choisir |
| B | lecteur de musique d'OpenBOR |
| A | voir les journaux |
| Y ou Affichage | quitter |

En jeu (réglage par défaut, modifiable dans les options d'OpenBOR) :

| Bouton | Action |
|---|---|
| Croix ou stick gauche | se déplacer |
| X | attaque |
| A | saut |
| Y | spécial |
| B | attaque 2 |
| LB / RB | attaques 3 / 4 |
| Menu | start / pause |
| Affichage | échap (menu d'OpenBOR) |

Le bouton B ne ferme pas l'appli.

### Limites connues

- Les musiques au vieux format **.bor** restent muettes (le moteur OpenBOR actuel ne les lit plus). Les musiques .ogg marchent.
- Les vidéos **WebM** des modules ne sont pas jouées.
- Pas d'OpenGL : l'image passe par le rendu SDL (Direct3D), ce qui suffit pour ces jeux 2D.
- Paquet signé avec un certificat personnel (CN=PapaGeekLab) : il s'installe en mode développeur, pas sur une Xbox en mode normal.

### Compiler soi-même

Il faut Windows, **Visual Studio 2022** (« Développement Desktop en C++ » + « Outils de la plateforme Windows universelle C++ (v143) »), [vcpkg](https://github.com/microsoft/vcpkg), Git for Windows et Python 3, plus un certificat de signature dans `Cert:\CurrentUser\My` dont le sujet est celui du `Package.appxmanifest` (à changer pour votre propre nom si besoin).

```
powershell -File build.ps1 -Vcpkg C:\chemin\vers\vcpkg -Thumbprint <empreinte du certificat>
```

Le script installe SDL2, libpng, zlib, libogg et libvorbis en version `x64-uwp` avec vcpkg, télécharge OpenBOR au commit `541e59c552`, applique `durango/patch/apply-patch.py`, puis fabrique le paquet `.msix` signé dans `build\paquets`.

Principales adaptations Xbox (détails dans les commentaires de `durango/patch/apply-patch.py`) :

- compilation avec le compilateur de Microsoft (OpenBOR est prévu pour GCC/MinGW) ;
- dossiers dans l'espace de l'appli (LocalState), mémoire lue par `MemoryManager` (seule méthode autorisée en UWP) ;
- manette Xbox par l'API GameController de SDL, avec un réglage par défaut ;
- la Xbox annonce un écran à 0 Hz : on prend 60 Hz (sinon division par zéro au lancement du jeu) ;
- retour des images .gif/.pcx/.bmp (lecteur d'OpenBOR de 2024, repris d'OpenBOR-Orbis) ;
- correction d'un bug d'OpenBOR dans `load_select_screen_info` (arguments lus avant d'être découpés).

### Signaler un problème

Ouvrez une [issue](https://github.com/PapaGeekLab/OpenBOR-Durango/issues) avec le nom du module et le contenu de `Logs\OpenBorLog.txt`. En cas de plantage, activez les rapports de plantage pour l'appli dans le Device Portal (onglet **Crash data**) et dites-le dans l'issue. **Ne joignez jamais de module ni de lien vers un module que vous n'avez pas le droit de partager.**

Le journal du projet : [papageeklab.com](https://papageeklab.com).

### Licence

BSD 3-Clause, comme OpenBOR. Voir [LICENSE](LICENSE) et [NOTICE.md](NOTICE.md).

---

## English

**OpenBOR-Durango** (shown as "OpenBOR" on the console) runs [OpenBOR](https://github.com/DCurrent/openbor), the free side-scrolling beat'em up engine, on an **Xbox One in Developer Mode**.
To our knowledge, this is the first port of OpenBOR as a modern (UWP) Xbox One app. A [PapaGeekLab](https://papageeklab.com) project, sibling of [OpenBOR-Orbis](https://github.com/PapaGeekLab/OpenBOR-Orbis) (PS4).

- Full screen 1920x1080, sound, Xbox controller mapped out of the box.
- OpenBOR's module menu to pick a .pak.
- Also reads older modules whose images are .gif, .pcx or .bmp.
- **No game is included.** You need your own .pak modules.
- **Developer Mode required** (Microsoft's official mode, no console modification). Tested on Xbox One S.

### Install

1. Put the Xbox in **Developer Mode** ("Xbox Dev Mode" app from the Microsoft Store) and enable the **Device Portal** in Dev Home.
2. Download `OpenBOR_X.Y.Z.0_x64.msix` and `Microsoft.VCLibs.x64.14.00.appx` from the [Releases](https://github.com/PapaGeekLab/OpenBOR-Durango/releases) page.
3. In the Device Portal (`https://<xbox-address>:11443`), **Home → My games & apps → Add**: pick the `.msix`, add the `.appx` as a dependency, and install.
   Or, from a Windows PC: `powershell -File installer-xbox.ps1 -Xbox <xbox-address>` (the script looks for the package in `build\paquets`).
4. In Dev Home, select **OpenBOR**, View button → **View details** → app type **Game** (about 5 GB of memory instead of 1 GB).
5. Start OpenBOR once: it creates its folders and shows "No modules In Paks Folder!".
6. Upload your `.pak` modules to the app's **`LocalState\Paks`** folder (Device Portal → **File explorer** → LocalAppData → OpenBOR → LocalState → Paks → Upload), then restart it.

With a single module, OpenBOR starts it right away. With two or more, it shows the menu.

| Folder (in LocalState) | Content |
|---|---|
| `Paks\` | your `.pak` modules |
| `Saves\` | module saves and settings |
| `Logs\` | OpenBOR logs (`OpenBorLog.txt`, `durango.txt`) |
| `ScreenShots\` | screenshots |

### Buttons

Module menu (the letters shown at the bottom of the screen are keyboard keys):

| Button | Action |
|---|---|
| X or Menu | start the module |
| Up / Down (d-pad or left stick) | select |
| B | OpenBOR music player |
| A | view logs |
| Y or View | quit |

In game (default mapping, can be changed in OpenBOR's options):

| Button | Action |
|---|---|
| D-pad or left stick | move |
| X | attack |
| A | jump |
| Y | special |
| B | attack 2 |
| LB / RB | attacks 3 / 4 |
| Menu | start / pause |
| View | escape (OpenBOR menu) |

The B button does not close the app.

### Known limits

- Music in the old **.bor** format stays silent (the current OpenBOR engine no longer reads it). .ogg music works.
- Module **WebM** videos are not played.
- No OpenGL: rendering goes through SDL's renderer (Direct3D), which is fine for these 2D games.
- The package is signed with a personal certificate (CN=PapaGeekLab): it installs in Developer Mode, not on a retail-mode Xbox.

### Build it yourself

You need Windows, **Visual Studio 2022** ("Desktop development with C++" + "C++ Universal Windows Platform tools (v143)"), [vcpkg](https://github.com/microsoft/vcpkg), Git for Windows and Python 3, plus a signing certificate in `Cert:\CurrentUser\My` whose subject matches the `Package.appxmanifest` Publisher (change it to your own name if needed).

```
powershell -File build.ps1 -Vcpkg C:\path\to\vcpkg -Thumbprint <certificate thumbprint>
```

The script installs SDL2, libpng, zlib, libogg and libvorbis for `x64-uwp` with vcpkg, downloads OpenBOR at commit `541e59c552`, applies `durango/patch/apply-patch.py`, then builds the signed `.msix` package in `build\paquets`.

Main Xbox changes (details in the comments of `durango/patch/apply-patch.py`):

- builds with Microsoft's compiler (OpenBOR targets GCC/MinGW);
- folders inside the app's space (LocalState), memory read through `MemoryManager` (the only way allowed in UWP);
- Xbox controller through SDL's GameController API, with a default mapping;
- the Xbox reports a 0 Hz display: we use 60 Hz (otherwise a division by zero when the game starts);
- .gif/.pcx/.bmp images back (OpenBOR's 2024 image loader, taken from OpenBOR-Orbis);
- fix for an OpenBOR bug in `load_select_screen_info` (arguments read before being parsed).

### Report a problem

Open an [issue](https://github.com/PapaGeekLab/OpenBOR-Durango/issues) with the module name and the content of `Logs\OpenBorLog.txt`. For a crash, enable crash dumps for the app in the Device Portal (**Crash data** tab) and say so in the issue. **Never attach a module, or a link to a module, that you are not allowed to share.**

Project journal: [papageeklab.com](https://papageeklab.com).

### Licence

BSD 3-Clause, like OpenBOR. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
