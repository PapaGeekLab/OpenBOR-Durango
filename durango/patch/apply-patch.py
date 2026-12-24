#!/usr/bin/env python3
"""OpenBOR-Durango : adapte les sources d'OpenBOR (commit 541e59c552) au compilateur
de Microsoft (MSVC) et à la Xbox One (UWP). Usage : python apply-patch.py <dossier engine>
Les sources d'origine ne sont jamais modifiées à la main : on repart de git à chaque fois."""
import os, re, sys

E = sys.argv[1]
def rd(p): return open(os.path.join(E, p), encoding='utf-8', errors='surrogateescape').read()
def wr(p, s): open(os.path.join(E, p), 'w', encoding='utf-8', errors='surrogateescape', newline='').write(s)
def sub(s, a, b, n=1):
    c = s.count(a)
    if c != n:
        raise SystemExit(f'patch: trouvé {c} fois au lieu de {n} : {a[:70]!r}')
    return s.replace(a, b)

# 1. Macros variadiques GNU « args... » -> « ... » / __VA_ARGS__ (MSVC ne connaît pas la forme GNU)
for p in ['openbor.h', 'source/openborscript/scriptcommon.h', 'source/preprocessorlib/pp_parser.c']:
    s = rd(p)
    s = re.sub(r'\bargs\.\.\.\)', '...)', s)
    s = s.replace('##args', '##__VA_ARGS__')
    wr(p, s)

# 2. constants.c : une chaîne de ~1500 « else if » fait déborder l'analyseur de MSVC (C1026).
#    Chaque test saute à la fin dès qu'il trouve, sans imbrication.
p = 'source/openborscript/constants.c'
s = rd(p)
for m in ['IICMPCONST(x)', 'ICMPCONST(x)', 'ICMPSCONSTA(x, y)', 'ICMPSCONSTB(x, y)', 'ICMPSCONSTC(x)', 'ICMPCONSTU64(x)']:
    i = s.index('#define ' + m + ' \\\n')
    j = s.index('\n\n', i)
    body = s[i:j]
    nb = body.replace('else if(', 'if(', 1)
    k = nb.rindex('}')
    nb = nb[:k] + '\tgoto durango_trouve;\\\n' + nb[k:]
    s = s[:i] + nb + s[j:]
s = sub(s, '''        ICMPCONST(WEAPON_STATE_LIMITED_USE)

        else
        {
            found = FALSE;
        }
''', '''        ICMPCONST(WEAPON_STATE_LIMITED_USE)

        found = FALSE;
durango_trouve:
''')
wr(p, s)

# 3. Tableaux de taille variable (VLA) : MSVC ne les accepte pas -> _alloca (même durée de vie)
p = 'openbor.c'
s = rd(p)
s = sub(s, 'int used_colors_map[maps_count];', 'int *used_colors_map = (int *)_alloca(sizeof(int) * maps_count);', 2)
s = sub(s, 'entity *example[set->maxplayers];', 'entity **example = (entity **)_alloca(sizeof(entity *) * set->maxplayers);')
s = sub(s, 'int ready[set->maxplayers];', 'int *ready = (int *)_alloca(sizeof(int) * set->maxplayers);')
s = '#include <malloc.h>\n' + s
wr(p, s)

p = 'sdl/control.c'
s = rd(p)
s = sub(s, 'char lname[strlen(name) + 1];', 'char *lname = (char *)_alloca(strlen(name) + 1);')
s = '#include <malloc.h>\n' + s
wr(p, s)

# 4. Arithmétique sur void* (extension GNU)
p = 'source/utils.c'
s = rd(p)
s = sub(s, 'memset( copy + old_size, 0,', 'memset( (char *)copy + old_size, 0,')
wr(p, s)

# 5. Démarrage Xbox : SDL fournit main() par SDL_winrt_main (pas de #undef main), dossier local de l'appli
p = 'sdl/sdlport.c'
s = rd(p)
s = sub(s, '#elif WIN\n#undef main\n#endif', '#elif WIN && !defined(DURANGO)\n#undef main\n#endif\n#ifdef DURANGO\n#include "durango.h"\n#endif')
s = sub(s, '\tsetSystemRam();\n\tinitSDL();\n', '#ifdef DURANGO\n\tdurango_init();\n#endif\n\tsetSystemRam();\n\tinitSDL();\n')
wr(p, s)

# 6. Réglages par défaut : pas d'OpenGL, plein écran
p = 'openbor.c'
s = rd(p)
s = sub(s, '    savedata.usegl = 1;\n    savedata.hwfilter = 1;\n', '    savedata.usegl = 1;\n    savedata.hwfilter = 1;\n    #ifdef DURANGO\n    savedata.usegl = 0;\n    savedata.fullscreen = 1;\n    #endif\n')
wr(p, s)

# 7. ram.c : pas de GlobalMemoryStatusEx / psapi dans une appli UWP -> MemoryManager (durango_winrt.cpp)
p = 'source/ramlib/ram.c'
s = rd(p)
s = sub(s, '#ifdef WIN\n#define _WIN32_WINNT 0x0500\n', '#ifdef DURANGO\n#include "durango.h"\n#elif defined(WIN)\n#define _WIN32_WINNT 0x0500\n')
s = sub(s, '''#if WIN
    MEMORYSTATUSEX stat;
    memset(&stat, 0, sizeof(MEMORYSTATUSEX));
    stat.dwLength = sizeof(MEMORYSTATUSEX);
    GlobalMemoryStatusEx(&stat);
    return stat.ullAvailPhys / byte_size;''', '''#if DURANGO
    return durango_ram_free() / byte_size;
#elif WIN
    MEMORYSTATUSEX stat;
    memset(&stat, 0, sizeof(MEMORYSTATUSEX));
    stat.dwLength = sizeof(MEMORYSTATUSEX);
    GlobalMemoryStatusEx(&stat);
    return stat.ullAvailPhys / byte_size;''')
s = sub(s, '''#if WIN
    MEMORYSTATUSEX stat;
    memset(&stat, 0, sizeof(MEMORYSTATUSEX));
    stat.dwLength = sizeof(MEMORYSTATUSEX);
    GlobalMemoryStatusEx(&stat);
    systemRam = stat.ullTotalPhys;''', '''#if DURANGO
    systemRam = durango_ram_total();
#elif WIN
    MEMORYSTATUSEX stat;
    memset(&stat, 0, sizeof(MEMORYSTATUSEX));
    stat.dwLength = sizeof(MEMORYSTATUSEX);
    GlobalMemoryStatusEx(&stat);
    systemRam = stat.ullTotalPhys;''')
s = sub(s, '''#ifdef WIN
    PROCESS_MEMORY_COUNTERS pmc;''', '''#ifdef DURANGO
    return durango_ram_used() / byte_size;
#elif defined(WIN)
    PROCESS_MEMORY_COUNTERS pmc;''')
wr(p, s)

# 8. Bug d'origine : GET_ARG(0) lu AVANT ParseArgs (variable non initialisée) dans load_select_screen_info
p = 'openbor.c'
s = rd(p)
s = sub(s, """        s_model *tempmodel;
        command = GET_ARG(0);

        if(!command || !command[0]) continue;
        ParseArgs(&arglist, save->selectLoad[i], argbuf);""", """        s_model *tempmodel;
        ParseArgs(&arglist, save->selectLoad[i], argbuf);
        command = GET_ARG(0);

        if(!command || !command[0]) continue;""")
wr(p, s)


# 9. Manette Xbox : lue par l'API GameController de SDL et rangée dans un ordre fixe
#    0 A, 1 B, 2 X, 3 Y, 4 LB, 5 RB, 6 Affichage, 7 Menu, 8 L3, 9 R3, 10..13 croix haut/bas/gauche/droite, 14 LT
#    (le stick gauche commande aussi la croix). Le bouton Affichage sert de touche Échap (menus d'OpenBOR).
p = 'sdl/control.c'
s = rd(p)
s = sub(s, '''    joysticks[i].NumHats = SDL_JoystickNumHats(joystick[i]);
    joysticks[i].NumAxes = SDL_JoystickNumAxes(joystick[i]);
    joysticks[i].NumButtons = SDL_JoystickNumButtons(joystick[i]);
''', '''    joysticks[i].NumHats = SDL_JoystickNumHats(joystick[i]);
    joysticks[i].NumAxes = SDL_JoystickNumAxes(joystick[i]);
    joysticks[i].NumButtons = SDL_JoystickNumButtons(joystick[i]);
#ifdef DURANGO
    durango_pad[i] = SDL_IsGameController(i) ? SDL_GameControllerOpen(i) : NULL;
    if(durango_pad[i]) { joysticks[i].NumHats = 0; joysticks[i].NumAxes = 0; joysticks[i].NumButtons = 15; }
#endif
''')
s = sub(s, '''			// combine axis, hat, and button state into a single value
			joysticks[i].Data = joysticks[i].Buttons;''', '''#ifdef DURANGO
			if(durango_pad[i])
			{
				SDL_GameController *g = durango_pad[i];
				static const int bt[10] = { SDL_CONTROLLER_BUTTON_A, SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_X, SDL_CONTROLLER_BUTTON_Y,
				    SDL_CONTROLLER_BUTTON_LEFTSHOULDER, SDL_CONTROLLER_BUTTON_RIGHTSHOULDER, SDL_CONTROLLER_BUTTON_BACK, SDL_CONTROLLER_BUTTON_START,
				    SDL_CONTROLLER_BUTTON_LEFTSTICK, SDL_CONTROLLER_BUTTON_RIGHTSTICK };
				int ax = SDL_GameControllerGetAxis(g, SDL_CONTROLLER_AXIS_LEFTX), ay = SDL_GameControllerGetAxis(g, SDL_CONTROLLER_AXIS_LEFTY);
				u64 b = 0;
				for(j = 0; j < 10; j++) if(SDL_GameControllerGetButton(g, bt[j])) b |= (u64)1 << j;
				if(SDL_GameControllerGetButton(g, SDL_CONTROLLER_BUTTON_DPAD_UP)    || ay < -2*T_AXIS) b |= (u64)1 << 10;
				if(SDL_GameControllerGetButton(g, SDL_CONTROLLER_BUTTON_DPAD_DOWN)  || ay >  2*T_AXIS) b |= (u64)1 << 11;
				if(SDL_GameControllerGetButton(g, SDL_CONTROLLER_BUTTON_DPAD_LEFT)  || ax < -2*T_AXIS) b |= (u64)1 << 12;
				if(SDL_GameControllerGetButton(g, SDL_CONTROLLER_BUTTON_DPAD_RIGHT) || ax >  2*T_AXIS) b |= (u64)1 << 13;
				if(SDL_GameControllerGetAxis(g, SDL_CONTROLLER_AXIS_TRIGGERLEFT) > 16000) b |= (u64)1 << 14;
				joysticks[i].Buttons = b; joysticks[i].Axes = joysticks[i].Hats = 0;
			}
#endif
			// combine axis, hat, and button state into a single value
			joysticks[i].Data = joysticks[i].Buttons;''')
s = sub(s, '''	getPads(keystate,keystate_def);
''', '''	getPads(keystate,keystate_def);
#ifdef DURANGO
	{
		int esc = 0;
		for(i = 0; i < JOY_LIST_TOTAL; i++)
			if(durango_pad[i] && SDL_GameControllerGetButton(durango_pad[i], SDL_CONTROLLER_BUTTON_BACK)) esc = 1;
		if(keystate) keystate[SDL_SCANCODE_ESCAPE] = esc;
	}
#endif
''')
i = s.index('#define T_AXIS 7000')
s = s[:i] + '#ifdef DURANGO\nstatic SDL_GameController *durango_pad[JOY_LIST_TOTAL];\n#endif\n' + s[i:]
wr(p, s)

p = 'openbor.c'
s = rd(p)
s = sub(s, '''void clearbuttons(int player)
{''', '''#ifdef DURANGO
static void durango_default_pad(int player)
{
#define DURANGO_JB(b) (JOY_LIST_FIRST + 1 + player * JOY_MAX_INPUTS + (b))
    savedata.keys[player][SDID_MOVEUP]    = DURANGO_JB(10);
    savedata.keys[player][SDID_MOVEDOWN]  = DURANGO_JB(11);
    savedata.keys[player][SDID_MOVELEFT]  = DURANGO_JB(12);
    savedata.keys[player][SDID_MOVERIGHT] = DURANGO_JB(13);
    savedata.keys[player][SDID_ATTACK]    = DURANGO_JB(2);
    savedata.keys[player][SDID_ATTACK2]   = DURANGO_JB(1);
    savedata.keys[player][SDID_ATTACK3]   = DURANGO_JB(4);
    savedata.keys[player][SDID_ATTACK4]   = DURANGO_JB(5);
    savedata.keys[player][SDID_JUMP]      = DURANGO_JB(0);
    savedata.keys[player][SDID_SPECIAL]   = DURANGO_JB(3);
    savedata.keys[player][SDID_START]     = DURANGO_JB(7);
    savedata.keys[player][SDID_SCREENSHOT] = CONTROL_NONE;
#undef DURANGO_JB
}
#endif

void clearbuttons(int player)
{''')
i = s.index('void clearbuttons(int player)\n{')
j = s.index('\n}\n', i)
s = s[:j] + '\n#ifdef DURANGO\n    if (player >= 0 && player < 4) durango_default_pad(player);\n#endif' + s[j:]
wr(p, s)

# 10. Bouton B de la Xbox : SDL le garde pour le jeu (sinon le système ferme l'appli)
p = 'sdl/video.c'
s = rd(p)
s = sub(s, '\tif(SDL_Init(init_flags) < 0)', '#ifdef DURANGO\n\tSDL_SetHint(SDL_HINT_WINRT_HANDLE_BACK_BUTTON, "1");\n#endif\n\tif(SDL_Init(init_flags) < 0)')
wr(p, s)

# 11. anciens modules : images .gif/.pcx/.bmp (loadimg.c d'OpenBOR 2024, repris du portage PS4)
import shutil
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'durango_loadimg_2024.c'), os.path.join(E, 'source', 'gamelib', 'loadimg.c'))
p = 'openbor.c'
s = rd(p)
s = sub(s, """        if(testpackfile(sprite_load->path, packfile) >= 0) {
            *sprite_load->sprite = loadsprite(sprite_load->path,
                                              sprite_load->x_offset,
                                              sprite_load->y_offset,
                                              pixelformat);
        }""", """        if(testpackfile(sprite_load->path, packfile) >= 0) {
            *sprite_load->sprite = loadsprite(sprite_load->path,
                                              sprite_load->x_offset,
                                              sprite_load->y_offset,
                                              pixelformat);
        }
#ifdef DURANGO
        else {
            /* anciens modules : meme sprite en .gif */
            char durango_gif[MAX_BUFFER_LEN];
            size_t durango_n = strlen(sprite_load->path);
            snprintf(durango_gif, sizeof(durango_gif), "%.*s.gif", (int)(durango_n - 4), sprite_load->path);
            if(testpackfile(durango_gif, packfile) >= 0) {
                *sprite_load->sprite = loadsprite(durango_gif,
                                                  sprite_load->x_offset,
                                                  sprite_load->y_offset,
                                                  pixelformat);
            }
        }
#endif""")
wr(p, s)

# 12. sdl/video.c : sur Xbox, SDL donne une frequence d'ecran de 0 Hz -> division par zero (openbor.c, 1000000/refresh)
p = 'sdl/video.c'
s = rd(p)
s = sub(s, """        return 60;
    return display_mode.refresh_rate;""", """        return 60;
    return display_mode.refresh_rate > 0 ? display_mode.refresh_rate : 60;""")
wr(p, s)

print('patch Durango applique')
