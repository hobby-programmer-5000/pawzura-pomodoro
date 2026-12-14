"""The app has no network function and must not load network code."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parent.parent
PROBE = """
import sys
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from pomodoro.app import Companion
from pomodoro.smoke import NETWORK_MODULES
app = QApplication([])
owner = Companion(app, QSettings(sys.argv[1], QSettings.Format.IniFormat), show_tray=False)
owner.toggle()
owner.pet.tick()
owner.show_options()
owner.options.licenses_button.click()
app.processEvents()
owner.shutdown()
print("loaded:", sorted(NETWORK_MODULES & set(sys.modules)))
"""


class OfflineTests(unittest.TestCase):
    def test_running_the_app_loads_no_network_module(self):
        with tempfile.TemporaryDirectory(prefix="pomodoro-offline-") as folder:
            env = os.environ.copy()
            env["QT_QPA_PLATFORM"] = "offscreen"
            result = subprocess.run([sys.executable, "-c", PROBE, str(Path(folder) / "settings.ini")],
                                    cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "loaded: []")


class PawzuraContractTests(unittest.TestCase):
    """TimerPet builds on internals of the pinned Pawzura Pet; a new pin must still have them."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def test_pinned_pet_still_offers_what_the_timer_pet_uses(self):
        from pawzura import pet as pawzura_pet
        from pomodoro.surfaces import TimerPet
        validate = pawzura_pet.safe_character
        pet = TimerPet("en", "right")
        try:
            self.assertIs(pawzura_pet.safe_character, validate, "Pawzura's validator must be put back")
            for name in ("px", "py", "pinned", "hovered", "reaction", "action", "phase", "direction",
                         "look_direction", "last_tick", "next_idle", "timer", "pointer_active"):
                self.assertTrue(hasattr(pet, name), name)
            for name in ("place_at", "set_placement", "resting_position", "reset_pointer", "cancel_bite",
                         "home", "react", "tick", "dispose", "screen_changed", "set_walk_direction"):
                self.assertTrue(callable(getattr(pawzura_pet.Pet, name, None)), name)
            for name in ("settings_requested", "placement_changed"):
                self.assertTrue(hasattr(pet, name), name)
            self.assertEqual(pet.timer.interval(), TimerPet.ACTIVE_MS)
        finally:
            pet.dispose()
            self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
