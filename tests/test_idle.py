"""A pet whose picture does not change must not keep repainting it."""
from pathlib import Path
import tempfile
from time import monotonic
import unittest
from unittest.mock import patch

from PySide6.QtCore import QPoint, QSettings
from PySide6.QtGui import QPixmap, QRegion
from PySide6.QtWidgets import QApplication

from pawzura.pet import Pet

from pomodoro.app import Companion


class IdleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory(prefix="pomodoro-idle-")
        store = QSettings(str(Path(self.folder.name) / "settings.ini"), QSettings.Format.IniFormat)
        store.setValue("effects", False)
        self.now, self.pose = 0.0, 0.0
        self.owner = Companion(self.app, store, lambda: self.now, show_tray=False,
                               pose_clock=lambda: self.pose)
        self.pet = self.owner.pet
        self.pet.next_idle = monotonic() + 3600  # No surprise wave during a test.

    def tearDown(self):
        self.owner.shutdown()
        self.app.aboutToQuit.disconnect(self.owner.shutdown)
        self.app.processEvents()
        self.folder.cleanup()

    def assert_no_repaint(self, ticks=5):
        self.pet.grab()  # Paint the current frame.
        with self.repaints() as update:
            for _ in range(ticks):
                self.pet.tick()
        update.assert_not_called()

    @staticmethod
    def repaints():
        """Repaint requests that get past TimerPet to the window itself."""
        return patch.object(Pet, "update", create=True)

    def test_seated_pet_keeps_its_frame_until_it_stands_up(self):
        owner, pet = self.owner, self.pet
        owner.set_work(1)
        owner.set_rest(1)
        owner.toggle()
        self.assertTrue(pet.animated)
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)
        self.now = 60
        owner.tick()
        self.pose += .3
        pet.tick()
        self.assertEqual(pet.posture.state, "sitting_down")
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)
        with self.repaints() as update:
            self.pose += .1
            pet.tick()
        update.assert_called()  # The transition itself is still animated.
        self.pose += 2
        pet.tick()
        self.assertEqual(pet.posture.state, "seated")
        self.assert_no_repaint()
        self.assertFalse(pet.animated)
        self.assertEqual(pet.timer.interval(), pet.IDLE_MS)
        self.now = 120
        with self.repaints() as update:
            owner.tick()
        update.assert_called()  # Waiting opens the eyes: one new frame, then idle again.
        self.assertEqual(owner.timer.phase, "waiting")
        self.assert_no_repaint()
        self.assertEqual(pet.timer.interval(), pet.IDLE_MS)
        owner.toggle()
        self.assertEqual(pet.posture.state, "standing_up")
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)

    def test_pinned_pet_idles_and_still_reacts(self):
        owner, pet = self.owner, self.pet
        owner.set_walking(False)
        pet.tick()
        self.assert_no_repaint()
        self.assertEqual(pet.timer.interval(), pet.IDLE_MS)
        with patch.object(pet, "place_at", wraps=pet.place_at) as place:
            pet.tick()
        place.assert_called()  # Pawzura's own tick still keeps a pinned pet on a valid screen.
        self.assertTrue(pet.react("hop"))
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)
        pet.reaction = None
        pet.tick()
        self.assertEqual(pet.timer.interval(), pet.IDLE_MS)
        pet.next_idle = 0  # The occasional wave is started by the slow tick too.
        pet.tick()
        self.assertEqual(pet.reaction["kind"], "wave")
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)
        pet.reaction = None
        pet.next_idle = monotonic() + 3600
        pet.tick()
        owner.set_walking(True)
        self.assertTrue(pet.animated)
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)

    def test_hover_pauses_and_look_changes_repaint(self):
        pet = self.pet
        self.assertTrue(pet.animated)
        pet.enterEvent(None)
        self.assertFalse(pet.animated)
        self.assertEqual(pet.timer.interval(), pet.IDLE_MS)
        pet.look_direction = 1
        self.assert_no_repaint()
        pet.look_direction = -1  # Set by a pointer move; the next tick must show it.
        with self.repaints() as update:
            pet.tick()
        update.assert_called_once()
        pet.leaveEvent(None)
        self.assertEqual(pet.timer.interval(), pet.ACTIVE_MS)

    def test_turning_and_badge_repaints_do_not_leave_a_stale_picture(self):
        owner, pet = self.owner, self.pet
        owner.set_walking(False)
        pet.tick()
        self.assert_no_repaint()
        with self.repaints() as update:
            owner.set_direction("left")
        update.assert_called()  # Turning a settled pet repaints at once.
        pet.grab()
        pet.direction = 1  # A change nobody announced, then only the badge is repainted.
        pet.render(QPixmap(pet.size()), QPoint(), QRegion(pet.badge.geometry()))
        self.assertNotEqual(pet.frame(), pet._painted)
        with self.repaints() as update:
            pet.tick()
        update.assert_called()  # The next tick still notices the stale body.
        pet.grab()
        self.assertEqual(pet.frame(), pet._painted)

    def test_stopped_timer_stays_stopped(self):
        pet = self.pet
        pet.timer.stop()
        pet.wake()
        pet.tick()
        self.assertFalse(pet.timer.isActive())
        self.owner.set_pet_visible(False)
        self.owner.toggle()
        self.assertFalse(pet.timer.isActive())


if __name__ == "__main__":
    unittest.main()
