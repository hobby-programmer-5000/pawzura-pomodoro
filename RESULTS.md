[English](RESULTS.md) · [한국어](RESULTS.ko.md)

# Windows 11 test results

These supplied records describe the alpha-1 source session with its Korean layout fix. Alpha 2 adds profile separation, startup controls and a standalone build; those changes require the separate A2 cases in [TESTING](TESTING.md) and release-specific binary checks.

The supplied Windows 11 session reports cover the timer, work → break → waiting transitions, effect controls, settings persistence, and lock/sleep recovery. They include automated and native GUI checks; the table distinguishes the methods. These are supplied session results, not an independent repeat of every Windows 11 scenario.

| Area | Recorded result |
| --- | --- |
| Automated checks | 202 passed: 187 recorded checks, 11 application tests and 4 DPI checks. |
| Additional real-clock effect combinations | 136 passed using Qt offscreen integration. These are not 136 manual OS pointer tests. |
| Native Windows 50/10-minute cycle | Work: 3000.158 seconds; break: 600.122 seconds. No missing or duplicate transitions were recorded. |
| 64 basic scenarios | 42 met all required conditions; 22 were partially completed or not run. |
| Additional native GUI checks | Invalid-settings recovery (F02), save failure and restored file access (F03), left-direction persistence after restart (P02), and returning the companion home in pinned/walking modes (P07). |

A Korean waiting-panel button-clipping issue was fixed by refreshing the hidden panel layout before measuring it. The added regression reproduces the sequence of a timed preview followed by an interactive waiting cue. The supplied post-fix automated receipt matched the archived alpha-1 layout fix and regression files. The long-cycle report does not bind its run to a source hash, so it is session-level evidence rather than a confirmed repeat against this exact fixed snapshot.

The 22 incomplete scenarios are not 22 recorded functional failures. Remaining coverage includes actual tray clicks, holding a button through a transition, Alt+Tab while dragging, all native exit/forced-termination variants, portrait/minimum-resolution displays, accessibility settings, projection/taskbar changes, exclusive fullscreen, RDP, docking and hibernation. Related automated checks do not replace those manual paths or hardware conditions.

A quiet performance comparison under the same workload is also pending. Window counts stayed constant during the long cycle, but concurrent effect tests prevent treating its CPU difference as a confirmed defect or a clean performance baseline.

Known observation: after settings-file access was restored, disk writes succeeded but the save-failure warning remained visible in the running QSettings instance. Persistence recovery and warning recovery are separate outcomes; the warning behavior remains unresolved.

Raw screenshots, profiles and logs remain local. Portable build procedures are in [BUILD](BUILD.md); release notes identify the exact binary's validation. These Windows 11 source-session results do not replace a separate Windows 11 check of the frozen EXE.

[Test scenarios](TESTING.md) · [Project README](README.md)

## Alpha 3 checks on Windows 10

The 0.1.0a3 source update was checked on native Windows 10 x64 build 19045 with standard CPython 3.14.7 and PySide6/Shiboken 6.12.0: **33 unittest tests passed with no skips**. Added coverage checks stationary sit/sleep/wait/rise, standing before travel, pause/pin/reset/rapid reversal, dragging while seated, bounded art validation and rendered eye/gait behavior. The disposable-profile native diagnostic passed in English/Korean on three connected screens, including pet/options/button renders. These are widget-driven checks, not a repeat of every manual Windows 11 or hardware case.

All four new GIF/MP4 demos passed complete decoding: 432 frames, 1280 × 800, 36 seconds each. Encoded sit/sleep/wait/rise scenes and captions were visually inspected in both languages. Wheels were inspected for exact new artwork bytes and all five license/policy files. A restricted-runner wheel cleanup failed with Windows access denied; the native build and inventory passed. The new offline document check validates links and artwork/license/media hashes.

Release-specific frozen checks are recorded with the exact release artifacts. Windows 11 frozen execution, hardware hot-plug/mixed-DPI posture transitions and live OS pointer behavior still need itemized manual evidence; historical alpha-1 results above do not establish those alpha-3 results.

The character-selection follow-up adds restart persistence, invalid-choice recovery and live switching during rest without resetting posture/timer/cue identity. Eight standing/walking/reaction renders of Classic matched alpha-2 pixels in both directions. English/Korean General options and both seated skins were inspected; the 36-second demos now show both choices. The initial switch test incorrectly measured cue identity before opening Options (which intentionally dismisses effects); the corrected fixture opens a fresh live cue first. Demo popup automation initially missed pointer movement; using the existing style-selector interaction fixed both language recordings. Earlier failed logs are retained locally.

The MIT follow-up removes only the explanation below the character picker. Both designs/data and original icons/demo imagery now use MIT; historical grants remain. The separate Licenses dialog and third-party notices are retained. New source/native/frozen/media checks are bound to the MIT candidate receipt.

## Version 0.2.0 source checks

On Windows 10 x64 build 19045, standard CPython 3.14.7 and PySide6 6.12.0: **38 tests passed, no skips**, including five visibility regressions. Coverage includes shared menu/checkbox state in EN/KO, persisted hiding and pinning, hidden work/break/wait/snooze, current-pose restoration without a movement catchup, monitor-area fitting, Home recovery, and mocked missing-tray fallback. The native disposable-profile diagnostic passed on three connected screens; EN/KO normal, hidden and 600 × 400 compact Options renders were inspected. Scrollable tabs keep controls reachable in a smaller logical work area. These are widget-driven and synthetic-clock checks, not actual OS tray clicks or a new hardware mixed-DPI/hot-plug test.

The first restricted-runner visibility run failed only while cleaning Python TemporaryDirectory folders (WinError 5); native execution passed. No real registry startup entry or production profile was used. Frozen output and CI evidence are recorded separately for the exact release. Existing 0.1.0a3 media hashes remain unchanged; the old recordings do not demonstrate the 0.2.0 visibility feature. Windows 11 frozen/hardware/manual-input coverage remains pending as described above.

## Version 0.2.1 source checks

Version 0.2.1 changes no feature. On Windows 10 x64 build 19045, standard CPython 3.14.11 and PySide6 6.12.0: **47 tests passed, no skips**. Eight of the nine new tests were run against the 0.2.0 code and fail there. They cover a settled companion that is not repainted, the 33 ms / 250 ms tick, a countdown that changes only its own line of a reminder, a single Licenses window, no network module loaded, and the attributes of the pinned Pawzura `Pet` that this app relies on.

- Drawing: 6,912 rendered frames (both characters, both directions, walking, reactions, seated poses) were compared with 0.2.0 by hash. None differ.
- Random operation: 60 seeds of 400 steps on the offscreen platform with invariant checks. No failure.
- Real windows: after three countdown changes the reminder panel on screen matched the widget's own rendering with no differing pixel.
- CPU per second in a new process, median of three runs alternating with 0.2.0 on a machine with other load: seated break 55.7 ms to 2.9 ms, waiting 51.7 ms to 1.7 ms, pinned 61.8 ms to 4.6 ms, dim reminder kept for the interval 104.0 ms to 69.3 ms. Walking did not change measurably (76.2 ms and 82.4 ms, within run-to-run variation).
- Cold start from source, imports included, median of five alternating runs: 934 ms to 710 ms. The network modules that are no longer imported account for the difference.
- The comparison and measurement scripts for the six items in this list are not part of this repository; the figures are a local record.
- The first frame of a new process is not faster. Pens and paths are now built once and reused, which only helps the frames after it.

A fresh environment built from the documented steps failed on 0.2.0: the license collector copied the code of `packaging.licenses`, and the distribution check then rejected its `__pycache__`. The collector now skips code files. A review before release found that a repaint of the badge alone could leave a settled companion facing the old way after its direction changed; that is fixed and tested. Sleep/resume and monitor hot-plug were not tested. While pinned or hovered, Pawzura's own tick now runs four times a second instead of thirty.

## Version 0.3.0 source checks

Version 0.3.0 redesigns the Options dialog, multi-monitor screen overlays, context menus and floating companion badge around a W3C DTCG 2025.10 token system ([DESIGN.md](DESIGN.md)) while keeping all existing settings, zero-network guarantees and idle-CPU behavior. On Windows 10 x64 build 19045, standard CPython 3.14.11 and PySide6 6.12.0: **50 tests passed, no skips**, including three new design-system tests (`tests/test_design_system.py`) checking 1:1 token parity with `pomodoro/design/tokens.dtcg.json`, `25/5`·`50/10`·`90/20` quick presets, the 3-transition Visual effects overview strip, phase-aware companion badge styling and the bounded `<= 640px` floating top banner.

- Standalone design audits (`design_auditor.py`) passed with zero `P0`–`P3` findings across `DESIGN.md`, `pomodoro/design/tokens.dtcg.json` (73 tokens), `pomodoro/design/tokens.resolver.json`, EN/KO microcopy (`pomodoro/text.py`), WCAG 2.2 AA/AAA + advisory APCA contrast checks, and Machado CVD palette verification (`#D94B64`, `#38B6C9`, `#F2C65A`: min OKLab ΔE normal `0.250`, protanopia `0.189`, deuteranopia `0.1455`, tritanopia `0.2394`).
- The isolated disposable-profile native diagnostic (`--smoke-check`) passed in English and Korean on three connected screens with zero loaded network modules; rendered EN/KO Options (General, Visual effects, 600 × 400 compact), companion badge and all five overlay styles were visually inspected.
- Remaining manual/hardware scope is unchanged: sleep/resume, monitor hot-plug, Windows 11 frozen execution, mixed-DPI hardware and live OS tray-pointer interactions.
