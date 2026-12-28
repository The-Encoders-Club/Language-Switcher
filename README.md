# Language Switcher Submod (MAS & Just Natsuki)

[English](#-english) | [Español](#-español)

---

## English

A single-file Ren'Py submod that lets you switch the game's language **on the fly (hot-swap, no restart required)** independently of your Android device's system language, keeping your choice saved across restarts.

Designed and tested for **Monika After Story (MAS)** and **Just Natsuki (JN)** Android ports, and compatible with **Ren'Py 6.99.12, 7.x, and 8.x** (PC and Android).

### Features

- **Hot-switching without restarting:** Calls `renpy.change_language()` directly and refreshes the UI immediately with `renpy.restart_interaction()`.
- **Independent of device locale:** Your selected language overrides the port's `options.rpy` language logic (`init -990` on MAS / `init 1501` on Just Natsuki).
- **True persistence (including English / `None`):** Avoids `default persistent...` (which in Ren'Py 6.99.12 resets `None` back to the default on restart) by encoding English as `"__english__"` and unset as `"__unset__"`.
- **Automatic language detection:** Lists `English (Original)` plus every installed translation detected by `renpy.known_languages()` inside `game/tl/`.
- **MAS `style window` recursion fix:** Temporarily wraps `renpy.style.rebuild()` to break circular parent chains caused by dynamic dark/light mode style swapping (`mas_darkMode()` / `mas_swapStyle()`), then re-applies the active theme cleanly.
- **MAS live translation sync:** Updates `MAS_PRONOUN_GENDER_MAP` (`mas_setGenderPronouns()`), `renpy.license`, and executes registered `config.change_language_callbacks` (e.g., `windowreacts`, `hangman`).
- **Non-intrusive UI:** Adds a compact `🌐 Idioma` overlay button via `config.overlay_screens` without overriding core screens (`preferences`, `main_menu`, etc.).
- **Optional Submod Utils registration:** Registers automatically if `store.mas_submod_utils.Submod` is present.

### Compatibility

| Mod | Platform | Ren'Py | Folder |
| --- | --- | --- | --- |
| Monika After Story (0.12.20+) | Android / PC | 6.99.12+ | `game/Submods/` |
| Just Natsuki (1.3.5+) | Android / PC | 6.99.12+ | `game/submods/` |

### Installation

1. Download `language_switcher.rpy`.
2. Copy it into your game's submods folder:
   - **Monika After Story:** `game/Submods/language_switcher.rpy`
   - **Just Natsuki:** `game/submods/language_switcher.rpy`
   - *(On Android builds, make sure `game/submods/**` or `game/Submods/**` is included in your packaging `build.classify` rules.)*
3. Launch the game. Tap/click the **🌐 Idioma** button in the top-right corner and pick your preferred language.

### How It Works

1. **`init -900 python:`** runs right after MAS's `options.rpy` (`init -990`) and *before* translation init scripts (`zz_spanish.rpy`, `zz_calendar.rpy`, `screens.rpy`, `script-windowreacts.rpy`, `zz_hangman.rpy`), applying the saved override to `config.default_language`, `config.language` (if set), `renpy.game.preferences.language`, and `_preferences.language`.
2. **`init 2000 python:`** applies the same override again after Just Natsuki's `options.rpy` (`init 1501`), appends `submod_lang_button` to `config.overlay_screens`, and registers with `mas_submod_utils` if available.
3. When you select a language in-game:
   - Saves the choice in `persistent._submod_lang_override` (`"__english__"` for `None`) and flushes it via `renpy.save_persistent()`.
   - Wraps `renpy.style.rebuild()` with a cycle-breaker for `recursive styles` exceptions (e.g., `style window` in MAS 0.12.20 / Ren'Py 6.99.12.4.0).
   - Calls `renpy.change_language(lang_code)` (single-argument call, compatible with Ren'Py 6.99.12).
   - Restores the active MAS light/dark mode (`mas_darkMode`) and preserves `mas_globals.change_textbox`.
   - Syncs `MAS_PRONOUN_GENDER_MAP`, `renpy.license`, and `config.change_language_callbacks`.

### Customization

To add friendly display names for additional translations inside `game/tl/`, edit `_SUBMOD_LANG_LABELS` in `language_switcher.rpy`:

```python
_SUBMOD_LANG_LABELS = {
    None: "English (Original)",
    "spanish": "Español",
    "portuguese": "Português",
    "french": "Français",
}
```

Any language folder not listed here will still appear automatically with its capitalized folder name.

### Notes

- To reset back to following `options.rpy`, clear `persistent._submod_lang_override` (or delete/set it to `"__unset__"`).
- On MAS, a few init-only structures (such as `tl/spanish/zz_calendar.rpy` date/month names) will still apply cleanly on the next startup after switching, because the override runs at `init -900`.

---

## Español

Submod de un solo archivo para Ren'Py que permite cambiar el idioma del juego **en caliente (sin reiniciar)** y de forma independiente al idioma del dispositivo Android, manteniendo tu elección fija entre reinicios.

Diseñado y probado para puertos de Android de **Monika After Story (MAS)** y **Just Natsuki (JN)**, compatible con **Ren'Py 6.99.12, 7.x y 8.x** (PC y Android).

### Características

- **Cambio en caliente sin reiniciar:** Llama directamente a `renpy.change_language()` y refresca la interfaz al instante con `renpy.restart_interaction()`.
- **Independiente del idioma del teléfono:** La elección guardada prevalece sobre la lógica de `options.rpy` (`init -990` en MAS / `init 1501` en Just Natsuki).
- **Persistencia real (incluido English / `None`):** No usa `default persistent...` (en Ren'Py 6.99.12 sobrescribe `None` al reiniciar), sino que codifica English como `"__english__"` y sin elegir como `"__unset__"`.
- **Detección automática de idiomas:** Muestra `English (Original)` junto con cualquier traducción detectada por `renpy.known_languages()` en `game/tl/`.
- **Corrección del bucle de `style window` en MAS:** Envuelve temporalmente `renpy.style.rebuild()` para romper ciclos de herencia provocados por el cambio dinámico de modo claro/oscuro (`mas_darkMode()` / `mas_swapStyle()`) y vuelve a aplicar el tema activo.
- **Sincronización en vivo para MAS:** Actualiza `MAS_PRONOUN_GENDER_MAP` (`mas_setGenderPronouns()`), `renpy.license` y ejecuta los callbacks registrados en `config.change_language_callbacks` (`windowreacts`, `hangman`, etc.).
- **UI no intrusiva:** Agrega un botón discreto `🌐 Idioma` mediante `config.overlay_screens` sin sobrescribir pantallas base (`preferences`, `main_menu`, etc.).
- **Registro opcional en Submod Utils:** Se registra automáticamente si existe `store.mas_submod_utils.Submod`.

### Compatibilidad

| Mod | Plataforma | Ren'Py | Carpeta |
| --- | --- | --- | --- |
| Monika After Story (0.12.20+) | Android / PC | 6.99.12+ | `game/Submods/` |
| Just Natsuki (1.3.5+) | Android / PC | 6.99.12+ | `game/submods/` |

### Instalación

1. Descarga `language_switcher.rpy`.
2. Cópialo en la carpeta de submods del mod:
   - **Monika After Story:** `game/Submods/language_switcher.rpy`
   - **Just Natsuki:** `game/submods/language_switcher.rpy`
   - *(En builds de Android, asegúrate de incluir `game/submods/**` o `game/Submods/**` en tus reglas `build.classify` si compilas de forma selectiva.)*
3. Inicia el juego. Pulsa el botón **🌐 Idioma** en la esquina superior derecha y elige el idioma deseado.

### Cómo funciona

1. **`init -900 python:`** se ejecuta justo después del `options.rpy` de MAS (`init -990`) y *antes* de los scripts de traducción (`zz_spanish.rpy`, `zz_calendar.rpy`, `screens.rpy`, `script-windowreacts.rpy`, `zz_hangman.rpy`), aplicando el idioma guardado en `config.default_language`, `config.language` (si no es `None`), `renpy.game.preferences.language` y `_preferences.language`.
2. **`init 2000 python:`** vuelve a aplicar el idioma después del `options.rpy` de Just Natsuki (`init 1501`), añade `submod_lang_button` a `config.overlay_screens` y realiza el registro opcional en `mas_submod_utils`.
3. Al elegir un idioma en el juego:
   - Guarda la elección en `persistent._submod_lang_override` (`"__english__"` para `None`) y ejecuta `renpy.save_persistent()`.
   - Protege `renpy.style.rebuild()` para detectar y romper errores de `recursive styles` (como `style window` en MAS 0.12.20 / Ren'Py 6.99.12.4.0).
   - Llama a `renpy.change_language(lang_code)` con un solo argumento (compatible con Ren'Py 6.99.12).
   - Re-aplica el modo claro/oscuro activo en MAS (`mas_darkMode`) conservando `mas_globals.change_textbox`.
   - Sincroniza `MAS_PRONOUN_GENDER_MAP`, `renpy.license` y `config.change_language_callbacks`.

### Personalización

Para definir nombres amigables para otros idiomas instalados en `game/tl/`, edita `_SUBMOD_LANG_LABELS` en `language_switcher.rpy`:

```python
_SUBMOD_LANG_LABELS = {
    None: "English (Original)",
    "spanish": "Español",
    "portuguese": "Português",
    "french": "Français",
}
```

Cualquier carpeta de idioma que no esté en el diccionario aparecerá automáticamente con su nombre capitalizado.

### Notas

- Para volver a seguir el idioma de `options.rpy`, borra `persistent._submod_lang_override` o asígnale `"__unset__"`.
- En MAS, algunos datos que solo se inicializan al arrancar (como los nombres de meses/días en `tl/spanish/zz_calendar.rpy`) quedarán aplicados por completo en el siguiente inicio gracias al bloque `init -900`.
