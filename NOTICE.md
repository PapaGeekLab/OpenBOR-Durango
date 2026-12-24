# NOTICE / Crédits

OpenBOR-Durango is a port of **OpenBOR**, not a new engine. All the game engine work belongs to its authors.
OpenBOR-Durango est un portage d'**OpenBOR**, pas un nouveau moteur. Tout le travail sur le moteur revient à ses auteurs.

| Composant / Component | Auteurs / Authors | Licence | Lien / Link |
|---|---|---|---|
| OpenBOR | Senile Team, OpenBOR Team, DCurrent and contributors | BSD 3-Clause | https://github.com/DCurrent/openbor |
| SDL2 (WinRT/UWP backend, incl. `SDL_winrt_main_NonXAML.cpp`) | Sam Lantinga and contributors | zlib | https://github.com/libsdl-org/SDL |
| libpng | PNG Reference Library authors | libpng licence (PNG Reference Library License v2) | http://www.libpng.org |
| zlib | Jean-loup Gailly, Mark Adler | zlib | https://zlib.net |
| libogg, libvorbis | Xiph.Org Foundation | BSD 3-Clause | https://xiph.org |
| vcpkg (build tool only) | Microsoft and contributors | MIT | https://github.com/microsoft/vcpkg |

`durango/patch/durango_loadimg_2024.c` is OpenBOR's own `loadimg.c` from commit `c2cf576acf` (2024-04-23), as already used by [OpenBOR-Orbis](https://github.com/PapaGeekLab/OpenBOR-Orbis). It reads .gif, .pcx and .bmp images, which many older modules still use.
`durango/patch/durango_loadimg_2024.c` est le `loadimg.c` d'OpenBOR au commit `c2cf576acf` (23/04/2024), déjà utilisé par OpenBOR-Orbis. Il lit les images .gif, .pcx et .bmp, encore utilisées par beaucoup d'anciens modules.

The app icons in `durango/Assets/` were drawn for this project (text only, no third-party logo).
Les icônes de l'appli dans `durango/Assets/` ont été dessinées pour ce projet (texte seulement, aucun logo d'un tiers).

Xbox and Xbox One are trademarks of Microsoft Corporation. This project is not affiliated with or endorsed by Microsoft. "Durango" is only the public codename of the Xbox One, used here to name the port.
Xbox et Xbox One sont des marques de Microsoft Corporation. Ce projet n'est ni affilié à Microsoft ni approuvé par Microsoft. « Durango » est seulement le nom de code public de la Xbox One, utilisé ici pour nommer le portage.
