import json
from pathlib import Path
import tempfile
import unittest

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from pomodoro.app import Companion
from pomodoro.theme import DARK, LIGHT, phase_accent_dark


ROOT = Path(__file__).resolve().parent.parent


class DesignSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory(prefix="pomodoro-design-")
        self.store = QSettings(str(Path(self.folder.name) / "settings.ini"), QSettings.Format.IniFormat)
        self.now = 0.0
        self.owner = Companion(self.app, self.store, lambda: self.now, show_tray=False)

    def tearDown(self):
        if self.owner.options:
            self.owner.options.close()
        self.owner.shutdown()
        self.app.aboutToQuit.disconnect(self.owner.shutdown)
        self.app.processEvents()
        self.folder.cleanup()

    def test_theme_tokens_match_dtcg_source_of_truth(self):
        data = json.loads((ROOT / "pomodoro" / "design" / "tokens.dtcg.json").read_text(encoding="utf-8"))
        prim = data["primitive"]["color"]
        self.assertEqual(LIGHT["surface_canvas"], prim["cream-50"]["$value"]["hex"])
        self.assertEqual(LIGHT["surface_raised"], prim["white-0"]["$value"]["hex"])
        self.assertEqual(LIGHT["ink_primary"], prim["plum-900"]["$value"]["hex"])
        self.assertEqual(LIGHT["ink_muted"], prim["plum-600"]["$value"]["hex"])
        self.assertEqual(LIGHT["accent_primary"], prim["tomato"]["$root"]["$value"]["hex"])
        self.assertEqual(DARK["surface_canvas"], prim["nocturne-950"]["$value"]["hex"])
        self.assertEqual(DARK["surface_raised"], prim["nocturne-900"]["$value"]["hex"])
        self.assertEqual(DARK["ink_primary"], prim["ivory-50"]["$value"]["hex"])
        self.assertEqual(DARK["ink_muted"], prim["lilac-200"]["$value"]["hex"])
        self.assertEqual(DARK["accent_primary"], prim["mint"]["apron"]["$value"]["hex"])
        self.assertEqual(DARK["phase_work"], prim["tomato"]["luminous"]["$value"]["hex"])
        self.assertEqual(DARK["phase_break"], prim["mint"]["teal"]["$value"]["hex"])
        self.assertEqual(DARK["phase_waiting"], prim["amber"]["pocket"]["$value"]["hex"])

    def test_presets_and_event_overview_strip_synchronize_controls(self):
        owner = self.owner
        owner.show_options()
        opts = owner.options
        self.assertTrue(opts.preset_buttons[(50, 10)].property("active"))
        opts.preset_buttons[(25, 5)].click()
        self.assertEqual((owner.timer.work, owner.timer.rest), (25, 5))
        self.assertTrue(opts.preset_buttons[(25, 5)].property("active"))
        self.assertFalse(opts.preset_buttons[(50, 10)].property("active"))
        opts.preset_buttons[(90, 20)].click()
        self.assertEqual((owner.timer.work, owner.timer.rest), (90, 20))
        self.assertTrue(opts.preset_buttons[(90, 20)].property("active"))
        opts.restore_durations.click()
        self.assertEqual((owner.timer.work, owner.timer.rest), (50, 10))

        ui = opts.effect_options
        ui.event_cards["break"].click()
        self.assertEqual(ui.event.currentData(), "break")
        self.assertTrue(ui.event_cards["break"].property("selected"))
        self.assertFalse(ui.event_cards["waiting"].property("selected"))
        owner.set_language("ko")
        self.assertIn("휴식 시작", ui.event_cards["break"].text())
        self.assertIn("반투명 덮개", ui.event_cards["break"].text())

    def test_phase_aware_badge_and_bounded_floating_banner(self):
        owner = self.owner
        owner.set_work(1)
        owner.set_rest(1)
        owner.toggle()
        self.assertIn(phase_accent_dark("work"), owner.pet.badge.styleSheet())
        self.now = 60
        owner.tick()
        self.assertIn(phase_accent_dark("break"), owner.pet.badge.styleSheet())
        self.now = 120
        owner.tick()
        self.assertIn(phase_accent_dark("waiting"), owner.pet.badge.styleSheet())

        owner.set_cue("waiting", "banner", "click", 3, False)
        owner.preview_effect("waiting")
        owner.cues.animation.setCurrentTime(220)
        self.app.processEvents()
        window = next(iter(owner.cues.windows.values()))
        self.assertLessEqual(window.panel.width(), 640)


if __name__ == "__main__":
    unittest.main()
