# DESIGN.md — Pawzura Pomodoro Design System Contract

> Pre-commit design contract governing Pawzura Pomodoro's Windows desktop companion, floating timer
> badge, multi-monitor screen cues, and Options dialog. Validated via `design_auditor.py`.

## 1. Domain & Viewing Context
- **Primary Discipline(s):** Native Desktop Utility (PySide6 / Qt6 on Windows 11) + Ambient Overlay HUD
- **Audience & Task:** Knowledge workers, engineers, and students focused on desktop screens who lose track of break intervals and need clear, calm, zero-friction work/break transitions without reaching for a smartphone.
- **Physical / Device Context:** Windows 11 desktop multi-monitor setups (`1920x1080` to `3840x2160` at `100%–200%` DPI scaling, plus compact `800x480` work areas where Options must stay usable at `600x400`). Ambient overlays sit over arbitrary light or dark applications.
- **Locale & Script(s):** `ko-KR` (KLREQ natural word spacing, polite concise Korean) + `en-US` (plain active English); live runtime language switching without restart.

## 2. Visual Thesis (Specific & Falsifiable — No Generic Adjectives)
- **Material & Tone:** Botanical Warm Studio — Options surfaces use warm archival cream paper (`#FAF7F2`) with crisp white elevated section cards (`#FFFFFF`), `1px` warm stone-plum hairline rules (`#E3DBD2`), and deep plum-charcoal ink (`#241D26`) sampled directly from the Sprout Tomato mascot's `#4B3447` outline. Multi-monitor screen cues and the floating companion badge use Warm Nocturne Plum-Charcoal (`#231E29` / `#1A161E`) with ivory ink (`#F7F3EC`) so the coral-red tomato and mint apron harmonize naturally over any bright or dark desktop wallpaper.
- **Reference Lineage:** Windows Fluent 2 tactile clarity & native desktop density + Session / Flow live timer header with quick presets (`25/5`, `50/10`, `90/20`) + Stretchly / BreakTimer calm ergonomic break prompts & per-transition overview strip + Dejal Time Out / Workrave respectful snooze & escape-hatch hierarchy.
- **Signature Restraint:** Every phase (`work`, `break`, `waiting`, `ready`, `paused`) is encoded redundantly through a CVD-verified 3-hue botanical triad (Tomato Coral `#D94B64`, Cool Mint-Teal `#38B6C9`, Apron Gold `#F2C65A`) paired with explicit bilingual phase badges and tabular-numeral countdowns—zero cold generic `#253248` navy slabs and zero unstyled Win32 grey forms.

## 3. Anti-Slop & Ethical UX Banlist (Explicit Prohibitions)
- No indigo/violet-to-cyan gradients, ambient neon blobs, or pure `#000000`/`#FFFFFF` OLED halation.
- No centered marketing hero or identical `rounded-2xl shadow-lg` feature cards inside a desktop utility.
- No unmodified `Inter`-only typography or gradient-clipped display headlines.
- No emoji used as functional UI icons (`🍅`, `🚀`, `✨`, `⚡`, `⏰`).
- No hardcoded magic colors scattered across widgets; all palette values derive from `pomodoro/design/tokens.dtcg.json` via `pomodoro/theme.py`.
- No deceptive dark patterns or punitive break locks: every interactive overlay keeps explicit, non-shaming postpone (`Remind in N min`), dismiss, and turn-off controls (Gray et al., 2024).
- No hollow AI marketing copy (all visible EN/KO copy verified via `design_auditor.py audit-copy`).
- Zero network calls or online font downloads (`test_offline.py` guarantees zero network modules loaded).

## 4. Color Palette, Normative Contrast & CVD Targets (OKLCH / DTCG `2025.10`)
- **Canvas (`semantic.color.surface-canvas`):** `#FAF7F2` / `oklch(0.977 0.007 81)` — Warm archival studio paper for Options window backdrop.
- **Raised Surface (`semantic.color.surface-raised`):** `#FFFFFF` / `oklch(1.000 0.000 0)` with `1px` `#E3DBD2` hairline border for grouped setting cards.
- **Primary Ink (`semantic.color.ink-primary`):** `#241D26` / `oklch(0.243 0.020 319)` — Normative WCAG 2.2 `15.37:1` AAA on canvas; Advisory APCA `Lc 98.8`.
- **Muted Ink (`semantic.color.ink-muted`):** `#5C5260` / `oklch(0.453 0.026 316)` — Normative WCAG 2.2 `6.94:1` AA on canvas (`7.42:1` AAA on card); Advisory APCA `Lc 81.2`.
- **Accent (`semantic.color.accent-primary`):** `#B8334A` / `oklch(0.529 0.169 15)` — Ripe Tomato primary CTA; Normative WCAG 2.2 `5.82:1` AA with `#FFFFFF` label (`5.44:1` on canvas); Advisory APCA `|Lc| 83.2`.
- **Dark Mode / Overlay Nocturne & CVD Spec:** Overlays & floating pet badge use tinted warm plum-charcoal canvas `#1A161E` (`L=0.206`) and raised panel `#231E29` (`L=0.246`) with `#F7F3EC` primary ink (`14.73:1` AAA, APCA `Lc -98.1`), `#DED6E0` muted ink (`11.2:1` AAA, APCA `Lc -79.4`), and `#8CE0C0` mint CTA with `#1A151E` ink (`11.57:1` AAA). Dim backdrop keeps exact alpha `95` (`rgba(22, 18, 26, 95)`). Categorical phase accents (`#D94B64` work, `#38B6C9` break, `#F2C65A` waiting) verified via `check-palette` (min OKLab ΔE: normal `0.250`, protanopia `0.189`, deuteranopia `0.146`, tritanopia `0.239`).

## 5. Typography & Script Hierarchy
- **Display / Countdown Face:** System offline stack (`Segoe UI Variable Display`, `Segoe UI`, `Malgun Gothic`) for headlines; monospace tabular digits (`Cascadia Mono`, `Consolas`, `Segoe UI`) for timer readouts so seconds never jitter horizontally.
- **Body / UI Face:** `Segoe UI Variable Text`, `Segoe UI`, `Malgun Gothic`, `Apple SD Gothic Neo`, sans-serif — native desktop legibility (`13px` UI chrome, `12px` secondary helper captions, `14px` section titles, `24px` Options countdown, `20px` overlay headline), 200% Windows DPI resilient.
- **Monospace / Data Face:** `Cascadia Mono`, `Consolas` — fixed-width numeric rhythm on countdowns (`50:00`) and badge pill.
- **Type Scale Ratio:** Restrained desktop hierarchy (`12px` caption → `13px` control → `14px` card heading → `20px` cue title → `24px` live timer) honoring compact `600x400` viewport safety.

## 6. Layout Geometry & Spatial Rhythm
- **Grid System:** Compact `4px` / `8px` desktop token scale (`8px` control gaps, `12px` card padding, `12px` section gaps). Options dialog (`540x560` default, resilient down to `600x400`) uses a sticky top Live Timer Header Card + 2-tab scrollable grouped cards + slim bottom utility bar (`Licenses`, `Close`).
- **Elevation Strategy:** Stepped warm tonal surfaces (`#FAF7F2` → `#FFFFFF` in Light Studio; `#1A161E` → `#231E29` → `#342D3D` in Dark Nocturne) separated by crisp `1px` hairline borders; zero heavy drop shadows or blur-heavy glassmorphism.
- **Density Mode:** Balanced native desktop utility (compact enough to avoid web-landing bloat, airy enough for calm focus transitions). Top `banner` overlay uses a centered floating island (`max-width: 640px`) rather than a full-monitor stretched slab.

## 7. Accessibility (WCAG 2.2 / WAI-ARIA APG) & Motion Constraints
- **Structural Hygiene:** Every form control has an explicit `QLabel.setBuddy(...)` association and accessible name; every clickable control maintains readable text labels (never icon-only ambiguous controls).
- **Keyboard & Focus (SC 2.4.11 / 2.4.13):** Clear `2px` `:focus` outline (`#B8334A` in light / `#8CE0C0` in dark, `>= 3:1` contrast) on all interactive Options controls; `Esc` closes Options cleanly; zero trapped focus on non-activating screen cues (`WindowDoesNotAcceptFocus`).
- **Touch / Pointer Targets (SC 2.5.8 / 2.5.5):** Primary and secondary buttons enforce `>= 32px` height in compact desktop forms and `>= 38px` height in screen cue overlays (`>= 24x24px` WCAG 2.2 AA floor) with `>= 8px` target separation.
- **Motion Physics:** Smooth `220ms` opacity fade on persistent cues, exact user-selected duration on timed cues, zero idle repaints (`test_idle.py` verified), and zero full-screen repaints on per-second countdown ticks (`test_effects.py` verified).

## 8. Voice & Microcopy Rules
- **Tone:** Direct, calm, respectful, and active (`Start work` / `작업 시작`, `Remind in 2 min` / `2분 뒤 다시 알림`). Korean uses consistent polite `해요`체 without robotic translationese.
- **State Copy:** Explicit templates for ready, work, break, paused, waiting, empty/hidden companion recovery, Windows startup availability, and storage save errors. Break overlays offer one quiet, optional physical-rest cue (inspired by Stretchly/BreakTimer) without guilt or nagging.
