# ==============================================================================
# Submod: Selector de Idioma Persistente en Caliente (Compatible con JN y MAS)
# ==============================================================================
# Permite cambiar el idioma del juego en caliente y de forma independiente al
# idioma del dispositivo Android, manteniéndolo fijo entre reinicios.
#
# Características:
# - Compatible con Just Natsuki (JN) y Monika After Story (MAS) en Ren'Py
#   6.99.12, 7.x y 8.x.
# - No usa `default persistent...` ni guarda `None` directamente (evita que
#   Ren'Py 6.99.12 sobrescriba `None` al reiniciar); usa `"__english__"` para
#   English (Original) y `"__unset__"` cuando nunca se ha elegido idioma.
# - Aplica el idioma persistente en `init -900` (después del `init -990` de
#   options.rpy en MAS y antes de zz_spanish.rpy / zz_calendar.rpy / screens)
#   y también en `init 2000` (después del `init 1501` de options.rpy en JN).
# - Cambia en caliente usando `renpy.change_language()` protegiendo
#   `renpy.style.rebuild()` para romper el bucle recursivo de `style window`
#   que aparece en MAS 0.12.20 / Ren'Py 6.99.12.4.0, y además actualiza
#   `MAS_PRONOUN_GENDER_MAP`, `renpy.license` y `config.change_language_callbacks`.
# ==============================================================================

init -900 python:
    def _submod_encode_lang(lang_code):
        if lang_code is None:
            return "__english__"
        return lang_code

    def _submod_decode_lang(stored):
        if stored is None or stored == "__unset__":
            return "__unset__"
        if stored == "__english__":
            return None
        return stored

    def _submod_apply_persistent_at_boot():
        raw = getattr(persistent, "_submod_lang_override", None)
        chosen = _submod_decode_lang(raw)
        if chosen != "__unset__":
            config.default_language = chosen
            if getattr(config, "language", None) is not None:
                config.language = chosen
            renpy.game.preferences.language = chosen
            try:
                _preferences.language = chosen
            except Exception:
                pass

    # En MAS, options.rpy corre en init -990; aplicar aquí permite que
    # zz_spanish.rpy, zz_calendar.rpy, screens.rpy y callbacks arranquen
    # ya con el idioma guardado por el usuario.
    _submod_apply_persistent_at_boot()


init -1 python:
    import re as _submod_re

    _SUBMOD_LANG_LABELS = {
        None: "English (Original)",
        "spanish": "Español",
        "portuguese": "Português",
    }

    _SUBMOD_SPANISH_PRONOUNS = {
        "o_a": {"M": "o", "F": "a", "X": "e"},
        "un_una": {"M": "un", "F": "una", "X": "un"},
        "el_la": {"M": "el", "F": "la", "X": "le"},
        "lo_la": {"M": "lo", "F": "la", "X": "le"},
        "e_a": {"M": "e", "F": "a", "X": "e"},
        "uno_una": {"M": "uno", "F": "una", "X": "une"},
        "el_ella": {"M": "él", "F": "ella", "X": "elle"},
        "cap_el_ella": {"M": "Él", "F": "Ella", "X": "Elle"},
        "al_ala": {"M": "al", "F": "a la", "X": "al"},
        "del_dela": {"M": "del", "F": "de la", "X": "del"},
        "hero": {"M": "héroe", "F": "heroína", "X": "héroe"},
        "buen_buena": {"M": "buen", "F": "buena", "X": "buene"},
        "dormilon_dormilona": {"M": "dormilón", "F": "dormilona", "X": "dormilón"},
        "or_ora": {"M": "or", "F": "ora", "X": "ore"},
        "on_ona": {"M": "ón", "F": "ona", "X": "one"},
        "amigo_amiga": {"M": "amigo", "F": "amiga", "X": "amigue"},
        "dor_dora": {"M": "dor", "F": "dora", "X": "dore"},
        "tores": {"M": "tores", "F": "toras", "X": "tores"},
    }

    _SUBMOD_ENGLISH_HERO = {"M": "hero", "F": "heroine", "X": "hero"}

    _SUBMOD_SPANISH_LICENSE = (
        "Este programa contiene software libre bajo varias licencias, "
        "incluyendo la Licencia Pública General Reducida de GNU. Una lista "
        "completa de software está disponible en https://www.renpy.org/license.html."
    )

    _submod_orig_license = getattr(renpy, "license", None)

    def _submod_get_available_languages():
        langs = [None]
        try:
            known = sorted(renpy.known_languages())
        except Exception:
            known = []
        for l in known:
            if l not in langs:
                langs.append(l)
        return langs

    def _submod_get_lang_label(lang_code):
        if lang_code in _SUBMOD_LANG_LABELS:
            return _SUBMOD_LANG_LABELS[lang_code]
        if lang_code is None:
            return "English (Original)"
        return lang_code.replace("_", " ").title()

    def _submod_current_language():
        return renpy.game.preferences.language

    def _submod_selected_language():
        raw = getattr(persistent, "_submod_lang_override", None)
        chosen = _submod_decode_lang(raw)
        if chosen != "__unset__":
            return chosen
        return renpy.game.preferences.language

    def _submod_break_style_cycles(hint_name=None):
        """Rompe cualquier bucle de herencia en renpy.style.styles apuntando
        el estilo en conflicto de vuelta a `default` (o None si es `default`)."""
        styles_dict = getattr(renpy.style, "styles", None)
        if not isinstance(styles_dict, dict):
            return False

        default_style = styles_dict.get(("default",))
        fixed = False

        def _fix_style(st):
            if st is None:
                return False
            target = default_style if (default_style is not None and st is not default_style) else None
            try:
                st.set_parent(target)
                return True
            except Exception:
                pass
            try:
                st.parent = ("default",) if target is not None else None
                return True
            except Exception:
                return False

        if hint_name:
            hint_key = hint_name if isinstance(hint_name, tuple) else tuple(hint_name.split())
            st = styles_dict.get(hint_key)
            if st is None and isinstance(hint_name, str):
                st = styles_dict.get((hint_name,))
            if st is not None and _fix_style(st):
                fixed = True

        for _key, start in list(styles_dict.items()):
            seen = set()
            cur = start
            while cur is not None:
                cid = id(cur)
                if cid in seen:
                    if _fix_style(cur):
                        fixed = True
                    break
                seen.add(cid)
                parent = getattr(cur, "parent", None)
                if parent is None:
                    break
                if hasattr(parent, "parent"):
                    cur = parent
                elif isinstance(parent, tuple):
                    cur = styles_dict.get(parent)
                else:
                    cur = styles_dict.get((parent,))

        return fixed

    def _submod_sync_mas_lang_state(lang_code):
        """Sincroniza mapas/callbacks de traducción de MAS al cambiar en caliente."""
        # Pronombres de MAS
        pmap = getattr(store, "MAS_PRONOUN_GENDER_MAP", None)
        if isinstance(pmap, dict):
            if lang_code == "spanish":
                pmap.update(_SUBMOD_SPANISH_PRONOUNS)
            else:
                pmap["hero"] = dict(_SUBMOD_ENGLISH_HERO)
            set_pronouns = getattr(store, "mas_setGenderPronouns", None)
            if callable(set_pronouns):
                try:
                    set_pronouns()
                except Exception:
                    pass

        # Licencia traducida en MAS
        if lang_code == "spanish":
            renpy.license = _SUBMOD_SPANISH_LICENSE
        elif _submod_orig_license is not None:
            renpy.license = _submod_orig_license

        # Callbacks registrados por la traducción (p. ej. windowreacts, hangman)
        callbacks = getattr(config, "change_language_callbacks", None)
        if callbacks:
            for cb in list(callbacks):
                try:
                    cb(lang_code)
                except TypeError:
                    try:
                        cb()
                    except Exception:
                        pass
                except Exception:
                    pass

    def _submod_apply_language(lang_code):
        """Guarda el idioma en persistent y lo cambia en caliente sin reiniciar."""
        persistent._submod_lang_override = _submod_encode_lang(lang_code)
        config.default_language = lang_code
        if getattr(config, "language", None) is not None:
            config.language = lang_code
        renpy.save_persistent()

        prev_dark = None
        prev_change_tbox = None
        if hasattr(store, "mas_globals"):
            prev_dark = getattr(store.mas_globals, "dark_mode", None)
            prev_change_tbox = getattr(store.mas_globals, "change_textbox", True)

        orig_rebuild = renpy.style.rebuild

        def _safe_rebuild():
            for _attempt in range(6):
                try:
                    return orig_rebuild()
                except Exception as exc:
                    msg = str(exc)
                    if "recursive styles" not in msg:
                        raise
                    m = _submod_re.search(r"style\s+(.+?)\s+is part of a loop", msg)
                    hint = m.group(1).strip() if m else None
                    if not _submod_break_style_cycles(hint):
                        return None
            return None

        renpy.style.rebuild = _safe_rebuild
        try:
            renpy.change_language(lang_code)

            # En MAS, re-aplicar el tema claro/oscuro activo después del rebuild
            if prev_dark is not None and hasattr(store, "mas_darkMode"):
                try:
                    store.mas_globals.change_textbox = prev_change_tbox
                    store.mas_darkMode(not prev_dark)
                except Exception:
                    pass
        finally:
            renpy.style.rebuild = orig_rebuild

        _submod_sync_mas_lang_state(lang_code)

        try:
            renpy.hide_screen("submod_lang_selector")
        except Exception:
            pass
        try:
            renpy.restart_interaction()
        except Exception:
            pass


## En Just Natsuki, options.rpy fuerza el idioma en init 1501; volver a
## aplicar aquí asegura compatibilidad con ambos mods.
init 2000 python:
    _submod_apply_persistent_at_boot()

    # Guardar licencia original (si ya estaba en inglés al arrancar)
    if renpy.game.preferences.language != "spanish":
        _submod_orig_license = getattr(renpy, "license", _submod_orig_license)

    ## Agregar el botón flotante al overlay sin modificar pantallas base
    if "submod_lang_button" not in config.overlay_screens:
        config.overlay_screens.append("submod_lang_button")

    ## Registro opcional en MAS Submod Updater / Submod Utils si está presente
    if hasattr(store, "mas_submod_utils") and hasattr(store.mas_submod_utils, "Submod"):
        try:
            store.mas_submod_utils.Submod(
                author="Port Submod",
                name="Language Switcher",
                description="Cambia el idioma del port en caliente e independientemente del sistema.",
                version="2.0.0",
            )
        except Exception:
            pass


## Botón discreto en la esquina superior derecha para abrir el selector.
screen submod_lang_button():
    zorder 150
    frame:
        background "#00000066"
        padding (8, 4)
        align (0.98, 0.02)
        textbutton "🌐 Idioma":
            text_size 18
            text_color "#FFFFFF"
            text_hover_color "#FFB7C5"
            action Show("submod_lang_selector")


## Pantalla modal para seleccionar el idioma
screen submod_lang_selector():
    modal True
    zorder 200

    add "#00000099"

    frame:
        align (0.5, 0.5)
        xsize 520
        padding (30, 26)
        background "#FFF0F5"

        vbox:
            spacing 16
            xfill True

            text "Seleccionar Idioma / Select Language":
                size 24
                bold True
                color "#5C2A41"
                xalign 0.5

            $ _current_lang_label = _submod_get_lang_label(_submod_current_language())
            text "Actual: [_current_lang_label]":
                size 18
                color "#7A4258"
                xalign 0.5

            null height 4

            vbox:
                spacing 10
                xfill True

                for lang_code in _submod_get_available_languages():
                    $ is_selected = (_submod_selected_language() == lang_code)
                    $ btn_label = _submod_get_lang_label(lang_code)
                    if is_selected:
                        $ btn_label = "✓ " + btn_label

                    textbutton btn_label:
                        xfill True
                        ysize 44
                        background ("#FFB7C5" if is_selected else "#FFFFFF")
                        hover_background "#FFD1DC"
                        text_size 20
                        text_color "#4A1E32"
                        text_xalign 0.5
                        action Function(_submod_apply_language, lang_code)

            null height 4

            textbutton "Cerrar / Close":
                xalign 0.5
                padding (24, 8)
                background "#D88EA3"
                hover_background "#C9758E"
                text_size 18
                text_color "#FFFFFF"
                action Hide("submod_lang_selector")
