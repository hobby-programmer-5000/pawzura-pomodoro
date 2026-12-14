from pathlib import Path
import json
import re
import sys

from PySide6.QtCore import QSettings, QSignalBlocker, QSize, Qt, QUrl
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout, QLabel,
    QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSpinBox,
    QTabWidget, QTextBrowser, QVBoxLayout, QWidget,
)

from .character import CHARACTERS
from .effects import EVENTS, STYLES, retention_choices
from .theme import (
    LICENSES_STYLESHEET, LIGHT, OPTIONS_STYLESHEET, make_mono_font,
    phase_badge_colors_light,
)
from .timer import MAX_MINUTES


PRESETS = ((25, 5), (50, 10), (90, 20))


def _section_card(compact=False):
    card = QFrame()
    card.setObjectName("sectionCard")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(12, 9 if compact else 11, 12, 9 if compact else 11)
    layout.setSpacing(6 if compact else 8)
    title = QLabel()
    title.setObjectName("sectionTitle")
    layout.addWidget(title)
    return card, layout, title


def _repolish(widget):
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)


class EffectOptions(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.setObjectName("scrollBody")
        self.controller = controller
        self.labels = {}
        self.event_cards = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(2, 2, 2, 2)
        root.setSpacing(8)

        # Card 1: 3-transition visual overview strip (Stretchly / BreakTimer inspired)
        overview_card, overview_layout, self.overview_title = _section_card(compact=True)
        strip = QHBoxLayout()
        strip.setSpacing(6)
        for index, event in enumerate(EVENTS):
            card_btn = QPushButton()
            card_btn.setProperty("eventCard", True)
            card_btn.setAutoDefault(False)
            card_btn.setMinimumWidth(0)
            card_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            card_btn.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            card_btn.clicked.connect(lambda _checked=False, idx=index: self.select_event(idx))
            strip.addWidget(card_btn, 1)
            self.event_cards[event] = card_btn
        overview_layout.addLayout(strip)
        root.addWidget(overview_card)

        # Card 2: Selected transition detail controls
        detail_card, detail_layout, self.detail_title = _section_card(compact=True)
        form = QFormLayout()
        form.setSpacing(6)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        detail_layout.addLayout(form)

        self.event = QComboBox()
        for event in EVENTS:
            self.event.addItem("", event)
        self.event.setCurrentIndex(2)
        self.event.activated.connect(self.refresh)
        self.add_field(form, "cue_event", self.event)

        self.style = QComboBox()
        for style in STYLES:
            self.style.addItem("", style)
        self.style.activated.connect(self.save_effect)
        self.add_field(form, "cue_style", self.style)

        self.retention = QComboBox()
        self.retention.activated.connect(self.save_effect)
        self.add_field(form, "cue_retention", self.retention)

        self.seconds = QSpinBox()
        self.seconds.setRange(1, 60)
        self.seconds.setKeyboardTracking(False)
        self.seconds.valueChanged.connect(self.save_effect)
        self.add_field(form, "cue_seconds", self.seconds)

        self.anywhere = QCheckBox()
        self.anywhere.clicked.connect(self.save_effect)
        form.addRow("", self.anywhere)

        self.snooze = QSpinBox()
        self.snooze.setRange(1, 30)
        self.snooze.setKeyboardTracking(False)
        self.snooze.valueChanged.connect(controller.set_snooze)
        self.add_field(form, "snooze_minutes", self.snooze)

        self.help = QLabel()
        self.help.setObjectName("mutedHelp")
        self.help.setWordWrap(True)
        detail_layout.addWidget(self.help)

        preview_row = QHBoxLayout()
        preview_row.setContentsMargins(0, 4, 0, 0)
        self.preview = QPushButton()
        self.preview.setObjectName("previewButton")
        self.preview.setAutoDefault(False)
        self.preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self.preview.clicked.connect(lambda: controller.preview_effect(self.event.currentData()))
        preview_row.addWidget(self.preview)
        preview_row.addStretch()
        detail_layout.addLayout(preview_row)

        root.addWidget(detail_card)
        root.addStretch()

    def select_event(self, index):
        self.event.setCurrentIndex(index)
        self.refresh()

    def add_field(self, form, key, widget):
        label = QLabel()
        label.setBuddy(widget)
        form.addRow(label, widget)
        self.labels[key] = label

    def refresh(self, *_):
        owner, event = self.controller, self.event.currentData()
        text, effect = owner.text, owner.cue_settings[event]
        self.overview_title.setText(text["section_events"])
        self.detail_title.setText(text["section_cue_detail"])
        for key, label in self.labels.items():
            label.setText(text[key])
        for index, value in enumerate(EVENTS):
            self.event.setItemText(index, text[f"event_{value}"])
            cue = owner.cue_settings[value]
            if cue.retention == "timed":
                retention_summary = text["retention_short_timed"].format(seconds=cue.seconds)
            else:
                retention_summary = text[f"retention_short_{cue.retention}"]
            summary = f"{text[f'event_short_{value}']}\n{text[f'style_{cue.style}']} · {retention_summary}"
            card_btn = self.event_cards[value]
            card_btn.setText(summary)
            card_btn.setProperty("selected", value == event)
            _repolish(card_btn)
        for index, value in enumerate(STYLES):
            self.style.setItemText(index, text[f"style_{value}"])
        self.style.setCurrentIndex(self.style.findData(effect.style))
        self.retention.clear()
        for value in retention_choices(event):
            self.retention.addItem(text[f"retention_{value}"], value)
        self.retention.setCurrentIndex(self.retention.findData(effect.retention))
        with QSignalBlocker(self.seconds), QSignalBlocker(self.snooze):
            self.seconds.setSuffix(text["unit_sec"])
            self.seconds.setValue(effect.seconds)
            self.snooze.setSuffix(text["unit_min"])
            self.snooze.setValue(owner.snooze_minutes)
        self.seconds.setEnabled(effect.retention == "timed")
        self.anywhere.setText(text["cue_anywhere"])
        self.anywhere.setChecked(effect.anywhere)
        self.anywhere.setEnabled(effect.interactive)
        self.help.setText(text["effects_help"])
        self.preview.setText(text["preview_effect"])

    def save_effect(self, *_):
        self.controller.set_cue(
            self.event.currentData(), self.style.currentData(), self.retention.currentData(),
            self.seconds.value(), self.anywhere.isChecked(),
        )


class Options(QDialog):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setMinimumWidth(480)
        self.setStyleSheet(OPTIONS_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # Sticky Live Timer Header Card (Session / Flow inspired)
        timer_card = QFrame()
        timer_card.setObjectName("timerCard")
        timer_card_layout = QVBoxLayout(timer_card)
        timer_card_layout.setContentsMargins(14, 10, 14, 10)
        timer_card_layout.setSpacing(8)

        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        self.avatar = QLabel()
        self.avatar.setFixedSize(44, 44)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_row.addWidget(self.avatar)

        status_col = QVBoxLayout()
        status_col.setSpacing(2)

        pill_row = QHBoxLayout()
        pill_row.setContentsMargins(0, 0, 0, 0)
        self.phase_pill = QLabel()
        self.phase_pill.setObjectName("phasePill")
        pill_row.addWidget(self.phase_pill)
        pill_row.addStretch()
        status_col.addLayout(pill_row)

        self.status = QLabel()
        self.status.setObjectName("timerReadout")
        self.status.setFont(make_mono_font(15, bold=True))
        status_col.addWidget(self.status)
        header_row.addLayout(status_col, 1)

        controls_row = QHBoxLayout()
        controls_row.setSpacing(6)
        self.toggle = QPushButton()
        self.toggle.setObjectName("primaryAction")
        self.toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle.clicked.connect(controller.toggle)
        controls_row.addWidget(self.toggle)

        self.reset = QPushButton()
        self.reset.setObjectName("quietAction")
        self.reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset.clicked.connect(controller.reset)
        controls_row.addWidget(self.reset)
        header_row.addLayout(controls_row)

        timer_card_layout.addLayout(header_row)

        self.progress = QProgressBar()
        self.progress.setObjectName("phaseProgress")
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1000)
        self.progress.setValue(0)
        timer_card_layout.addWidget(self.progress)

        layout.addWidget(timer_card)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setObjectName("optionsTabs")
        self.tabs.currentChanged.connect(self._activate_tab)
        layout.addWidget(self.tabs, 1)

        # General Tab (grouped into 3 clear desktop utility cards)
        general = QWidget()
        general.setObjectName("scrollBody")
        general_layout = QVBoxLayout(general)
        general_layout.setContentsMargins(2, 4, 2, 4)
        general_layout.setSpacing(10)

        self.fields = {}
        self.durations = {}
        self.preset_buttons = {}
        self.licenses_dialog = None

        # Card 1: Timer durations & presets
        timer_section, timer_sec_layout, self.timer_section_title = _section_card()
        timer_form = QFormLayout()
        timer_form.setSpacing(8)
        timer_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        timer_form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        timer_sec_layout.addLayout(timer_form)

        for key, value, callback in (
            ("work_minutes", controller.timer.work, controller.set_work),
            ("rest_minutes", controller.timer.rest, controller.set_rest),
        ):
            spin = QSpinBox()
            spin.setRange(1, MAX_MINUTES)
            spin.setValue(value)
            spin.setKeyboardTracking(False)
            spin.valueChanged.connect(callback)
            self.durations[key] = spin
            self.add_field(timer_form, key, spin)

        preset_row = QWidget()
        preset_layout = QHBoxLayout(preset_row)
        preset_layout.setContentsMargins(0, 2, 0, 0)
        preset_layout.setSpacing(6)
        for work_m, rest_m in PRESETS:
            btn = QPushButton(f"{work_m} / {rest_m}")
            btn.setProperty("preset", True)
            btn.setAutoDefault(False)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if (work_m, rest_m) == (50, 10):
                btn.clicked.connect(controller.restore_durations)
                self.restore_durations = btn
            else:
                btn.clicked.connect(
                    lambda _checked=False, w=work_m, r=rest_m: controller.set_durations(w, r)
                )
            preset_layout.addWidget(btn)
            self.preset_buttons[(work_m, rest_m)] = btn
        preset_layout.addStretch()
        self.add_field(timer_form, "presets", preset_row)
        self.fields["presets"].setBuddy(self.restore_durations)
        general_layout.addWidget(timer_section)

        # Card 2: Companion appearance & behavior
        pet_section, pet_sec_layout, self.pet_section_title = _section_card()
        pet_form = QFormLayout()
        pet_form.setSpacing(8)
        pet_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        pet_form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        pet_sec_layout.addLayout(pet_form)

        self.character = QComboBox()
        self.character.setIconSize(QSize(28, 28))
        for character in CHARACTERS:
            self.character.addItem(controller.make_icon(character), "", character)
        self.character.activated.connect(lambda _: controller.set_character(self.character.currentData()))
        self.add_field(pet_form, "character", self.character)

        self.pet_visible = QCheckBox()
        self.pet_visible.clicked.connect(controller.set_pet_visible)
        pet_sec_layout.addWidget(self.pet_visible)

        self.visibility_help = QLabel()
        self.visibility_help.setObjectName("mutedHelp")
        self.visibility_help.setWordWrap(True)
        pet_sec_layout.addWidget(self.visibility_help)

        self.walking = QCheckBox()
        self.walking.clicked.connect(controller.set_walking)
        pet_sec_layout.addWidget(self.walking)

        dir_form = QFormLayout()
        dir_form.setSpacing(8)
        dir_form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.direction = QComboBox()
        self.direction.addItems(["", ""])
        self.direction.activated.connect(lambda index: controller.set_direction(("left", "right")[index]))
        self.add_field(dir_form, "direction", self.direction)
        pet_sec_layout.addLayout(dir_form)
        general_layout.addWidget(pet_section)

        # Card 3: App & alerts
        app_section, app_sec_layout, self.app_section_title = _section_card()
        app_form = QFormLayout()
        app_form.setSpacing(8)
        app_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        app_form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        app_sec_layout.addLayout(app_form)

        self.language = QComboBox()
        self.language.addItem("English", "en")
        self.language.addItem("한국어", "ko")
        self.language.activated.connect(lambda _: controller.set_language(self.language.currentData()))
        self.add_field(app_form, "language", self.language)

        self.effects = QCheckBox()
        self.effects.clicked.connect(controller.set_effects)
        app_sec_layout.addWidget(self.effects)

        self.startup = QCheckBox()
        self.startup.clicked.connect(controller.set_startup)
        app_sec_layout.addWidget(self.startup)
        general_layout.addWidget(app_section)

        self.help = QLabel()
        self.help.setObjectName("mutedHelp")
        self.help.setWordWrap(True)
        general_layout.addWidget(self.help)
        general_layout.addStretch()

        self.general_scroll = self.scroll_tab(general)
        self.effect_options = EffectOptions(controller)
        self.scroll_tab(self.effect_options)

        self.save_status = QLabel()
        self.save_status.setObjectName("errorBanner")
        self.save_status.setWordWrap(True)
        layout.addWidget(self.save_status)

        # Slim bottom utility bar
        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 2, 0, 0)
        buttons.setSpacing(8)
        layout.addLayout(buttons)

        self.licenses_button = QPushButton()
        self.licenses_button.setObjectName("quietAction")
        self.licenses_button.setAutoDefault(False)
        self.licenses_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.licenses_button.clicked.connect(self.show_licenses)
        buttons.addWidget(self.licenses_button)
        buttons.addStretch()

        self.close_button = QPushButton()
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.clicked.connect(self.accept)
        buttons.addWidget(self.close_button)

        for button in (self.toggle, self.reset, self.close_button):
            button.setAutoDefault(False)

        self.resize(560, min(635, max(360, self.screen().availableGeometry().height() - 40)))

    def _activate_tab(self, index):
        scroll = self.tabs.widget(index)
        if isinstance(scroll, QScrollArea) and scroll.widget() is not None:
            content = scroll.widget()
            if content.layout() is not None:
                content.layout().invalidate()
                content.layout().activate()
            content.resize(scroll.viewport().width(),
                           max(scroll.viewport().height(), content.sizeHint().height()))
            scroll.verticalScrollBar().setRange(
                0, max(0, content.height() - scroll.viewport().height())
            )

    def scroll_tab(self, content):
        scroll = QScrollArea()
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        self.tabs.addTab(scroll, "")
        return scroll

    def add_field(self, form, key, widget):
        label = QLabel()
        label.setBuddy(widget)
        form.addRow(label, widget)
        self.fields[key] = label

    def refresh(self):
        owner, text = self.controller, self.controller.text
        self.setWindowTitle(f"Pawzura Pomodoro · {text['options']}")
        self.avatar.setPixmap(owner.make_icon().pixmap(44, 44))
        self.timer_section_title.setText(text["section_timer"])
        self.pet_section_title.setText(text["section_companion"])
        self.app_section_title.setText(text["section_app"])
        for key, label in self.fields.items():
            label.setText(text[key])
        for key, value in (("work_minutes", owner.timer.work), ("rest_minutes", owner.timer.rest)):
            with QSignalBlocker(self.durations[key]):
                self.durations[key].setSuffix(text["unit_min"])
                self.durations[key].setValue(value)
        for (work_m, rest_m), btn in self.preset_buttons.items():
            if (work_m, rest_m) == (50, 10):
                tip = text["restore_durations"]
            else:
                tip = text["preset_tooltip"].format(work=work_m, rest=rest_m)
            btn.setToolTip(tip)
            btn.setAccessibleName(tip)
            btn.setProperty("active", (owner.timer.work, owner.timer.rest) == (work_m, rest_m))
            _repolish(btn)
        self.language.setCurrentIndex(self.language.findData(owner.language))
        for index, character in enumerate(CHARACTERS):
            self.character.setItemText(index, text[f"character_{character}"])
        self.character.setCurrentIndex(self.character.findData(owner.character))
        self.effects.setText(text["effects"])
        self.effects.setChecked(owner.effects)
        self.pet_visible.setText(text["pet_visible"])
        self.pet_visible.setChecked(owner.pet_visible)
        self.visibility_help.setText(text["visibility_help"])
        self.walking.setText(text["walking"])
        self.walking.setChecked(owner.walking)
        self.startup.setText(text["startup"])
        self.startup.setEnabled(owner.startup is not None)
        self.startup.setChecked(owner.startup_enabled())
        self.startup.setToolTip(text["startup_help"] if owner.startup else text["startup_unavailable"])
        self.direction.setItemText(0, text["left"])
        self.direction.setItemText(1, text["right"])
        self.direction.setCurrentIndex(int(owner.direction == "right"))
        self.help.setText(text["help"])
        self.save_status.setText(text["save_error"])
        self.save_status.setVisible(owner.store.status() != QSettings.Status.NoError)
        self.reset.setText(text["reset"])
        self.close_button.setText(text["close"])
        self.licenses_button.setText(text["licenses"])
        self.tabs.setTabText(0, text["general_tab"])
        self.tabs.setTabText(1, text["effects_tab"])
        self.effect_options.refresh()
        self.update_timer(owner.countdown(), owner.toggle_label())

    def show_licenses(self):
        from . import __version__
        root = Path(__file__).resolve().parent.parent
        if getattr(sys, "frozen", False):
            beside_exe = Path(sys.executable).parent
            root = beside_exe if (beside_exe / "THIRD-PARTY-NOTICES.md").is_file() else Path(sys._MEIPASS)
        suffix = ".ko" if self.controller.language == "ko" else ""
        path = root / f"THIRD-PARTY-NOTICES{suffix}.md"
        try:
            content = path.read_text("utf-8")
        except (OSError, ValueError):
            QMessageBox.warning(self, "Pawzura Pomodoro", self.controller.text["licenses_missing"])
            return
        if self.licenses_dialog:
            # Replace the previous window instead of keeping one more copy per click.
            self.licenses_dialog.close()
            self.licenses_dialog.deleteLater()
        dialog = QDialog(self)
        self.licenses_dialog = dialog
        dialog.setStyleSheet(LICENSES_STYLESHEET)
        dialog.setWindowTitle(f"Pawzura Pomodoro {__version__} · {self.controller.text['licenses']}")
        dialog.resize(640, 440)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)
        browser = QTextBrowser()
        browser.setSearchPaths([str(root)])
        browser.document().setBaseUrl(QUrl.fromLocalFile(str(root) + "/"))
        browser.setOpenExternalLinks(True)
        info = root / "BUILD-INFO.json"
        try:
            metadata = json.loads(info.read_text("utf-8")) if info.stat().st_size < 128000 else {}
            commit = metadata.get("commit") if isinstance(metadata, dict) else None
            if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
                url = "https://github.com/hobby-programmer-5000/pawzura-pomodoro/tree/" + commit
                content = f"[{self.controller.text['build_source']}]({url})\n\n" + content
        except (OSError, ValueError):
            pass
        browser.setMarkdown(content)
        layout.addWidget(browser)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        button = QPushButton(self.controller.text["close"])
        button.clicked.connect(dialog.accept)
        btn_row.addWidget(button)
        layout.addLayout(btn_row)
        dialog.show()

    def update_timer(self, countdown, action):
        owner = self.controller
        timer = owner.timer
        phase_key = "paused" if timer.paused else timer.phase
        bg, fg, border = phase_badge_colors_light(timer.phase, timer.paused)
        self.phase_pill.setText(owner.text[phase_key])
        self.phase_pill.setStyleSheet(
            f"background: {bg}; color: {fg}; border: 1px solid {border};"
            f"border-radius: 9px; padding: 1px 9px; font-size: 11px; font-weight: 700;"
        )
        _, _, clock_text = countdown.rpartition(" · ")
        self.status.setText(clock_text or countdown)
        self.status.setAccessibleName(countdown)
        self.toggle.setText(action)
        self.reset.setEnabled(timer.phase != "ready")

        if timer.phase == "ready":
            value = 0
        elif timer.phase == "waiting":
            value = 1000
        else:
            total = max(1, timer.minutes * 60)
            elapsed = max(0, total - timer.seconds)
            value = int(round((elapsed / total) * 1000))
        self.progress.setValue(value)
        chunk_color = (
            LIGHT["phase_break"] if timer.phase == "break"
            else LIGHT["phase_waiting"] if (timer.paused or timer.phase == "waiting")
            else LIGHT["phase_work"]
        )
        self.progress.setStyleSheet(
            f"QProgressBar#phaseProgress {{ background: {LIGHT['surface_recessed']}; border: none; border-radius: 3px; max-height: 6px; min-height: 6px; }}"
            f"QProgressBar#phaseProgress::chunk {{ background: {chunk_color}; border-radius: 3px; }}"
        )
