# Language Switcher — The Encoders Club
# The host supplies the Submods screen and the installed translations.

init -990 python hide:
    framework = getattr(store, "mas_submod_utils", None) or getattr(store, "jn_submod_utils", None)
    if framework is not None:
        framework.Submod(
            author="The Encoders Club",
            name="Language Switcher",
            description=_("Switch languages without leaving the game. Your choice is saved for your next visit."),
            version="1.0.0",
            settings_pane="tec_language_settings"
        )

init -900 python:
    def _tec_restore_language():
        # Keep the original sentinel so English survives the port's locale detection.
        saved = getattr(persistent, "_submod_lang_override", None)
        if saved in (None, "__unset__"):
            return
        if saved == "__english__":
            saved = None
        elif saved not in renpy.known_languages():
            return

        config.default_language = saved
        _preferences.language = saved

    _tec_restore_language()

init -1 python:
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

    def _tec_language_name(code):
        return {None: "English", "spanish": "Español", "portuguese": "Português"}.get(
            code, (code or "").replace("_", " ").title()
        )

    def _tec_sync_mas(code):
        if not hasattr(store, "mas_submod_utils"):
            return
        mapping = getattr(store, "MAS_PRONOUN_GENDER_MAP", None)
        if mapping is not None:
            if code == "spanish":
                mapping.update(_SUBMOD_SPANISH_PRONOUNS)
            else:
                mapping["hero"] = dict(_SUBMOD_ENGLISH_HERO)
            if hasattr(store, "mas_set_pronouns"):
                store.mas_set_pronouns()

        if code == "spanish":
            renpy.license = _SUBMOD_SPANISH_LICENSE
        elif _submod_orig_license is not None:
            renpy.license = _submod_orig_license

    def _tec_cycle_language(step):
        codes = [None] + sorted(renpy.known_languages())
        current = _preferences.language
        index = codes.index(current) if current in codes else 0
        code = codes[(index + step) % len(codes)]
        if code == current:
            return

        # MAS aliases say_window to window and swaps base styles in dark mode.
        # Restore independent objects while Ren'Py reapplies parent links.
        aliases = {}
        if hasattr(store, "mas_ui"):
            originals = dict(mas_ui.style_stash)
            originals["say_window"] = _tec_say_window
            for name, original in originals.items():
                active = getattr(style, name)
                if active is not original:
                    aliases[name] = active
                    setattr(style, name, original)
        try:
            # Ren'Py runs change_language_callbacks itself, exactly once.
            renpy.change_language(code)
            _tec_sync_mas(code)
        finally:
            for name, active in aliases.items():
                setattr(style, name, active)
            if aliases:
                style.rebuild()

        # Ren'Py 6 caches faces by logical path, shared by the base font
        # and tl/<language>/. Let the loader resolve the new path on redraw.
        renpy.renpy.text.text.layout_cache_clear()
        renpy.renpy.text.font.free_memory()
        persistent._submod_lang_override = "__english__" if code is None else code
        config.default_language = code
        renpy.save_persistent()
        renpy.restart_interaction()

# Older JN builds assigned the language at init 1501.
init 2000 python:
    if hasattr(store, "mas_ui"):
        _tec_say_window = style.say_window
    _tec_restore_language()

screen tec_language_settings():
    hbox:
        spacing 8

        text _("Language:"):
            style "check_button_text"
            yalign 0.5

        textbutton "<":
            style "check_button"
            foreground None
            padding (12, 6, 12, 6)
            action Function(_tec_cycle_language, -1)
            sensitive bool(renpy.known_languages())

        text _tec_language_name(_preferences.language):
            style "check_button_text"
            yalign 0.5
            min_width 110
            text_align 0.5

        textbutton ">":
            style "check_button"
            foreground None
            padding (12, 6, 12, 6)
            action Function(_tec_cycle_language, 1)
            sensitive bool(renpy.known_languages())

translate spanish strings:
    old "Switch languages without leaving the game. Your choice is saved for your next visit."
    new "Cambia de idioma sin salir del juego, tu elección queda guardada de forma persistente."

    old "Language:"
    new "Idioma:"
