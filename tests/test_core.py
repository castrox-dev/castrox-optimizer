"""Testes basicos do CASTROX Optimizer v3."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from castrox.config import APP_VERSION, OPTIMIZE_MODES, PROFILE_LABELS
from castrox.hardware import get_hardware_profile, is_win11
from castrox.optimizer_engine import OptimizeEngine, OptimizeOptions
from castrox.profiles_io import export_profile, import_profile
from castrox.registry_tweaks import TWEAK_LIST, filter_for_os, get_telemetry_tweak_ids
from castrox.report import build_report, format_report_text
from castrox.services import SERVICE_LIST, get_telemetry_service_names


class TestConfig(unittest.TestCase):
    def test_version(self):
        self.assertEqual(APP_VERSION, "3.0.0")

    def test_profiles(self):
        self.assertIn("notebook", PROFILE_LABELS)
        self.assertEqual(len(OPTIMIZE_MODES), 3)


class TestHardware(unittest.TestCase):
    def test_profile(self):
        hw = get_hardware_profile()
        self.assertIn("ram_gb", hw)
        self.assertIn("suggested_profile", hw)
        self.assertIsInstance(is_win11(), bool)


class TestRegistry(unittest.TestCase):
    def test_tweaks_exist(self):
        self.assertGreater(len(TWEAK_LIST), 20)

    def test_telemetry_ids(self):
        ids = get_telemetry_tweak_ids()
        self.assertGreater(len(ids), 5)
        for tid in ids:
            self.assertTrue(any(t["id"] == tid for t in TWEAK_LIST))

    def test_filter_os(self):
        filtered = filter_for_os([t["id"] for t in TWEAK_LIST], is_win11())
        self.assertGreater(len(filtered), 10)


class TestEngine(unittest.TestCase):
    def test_build_profile(self):
        engine = OptimizeEngine()
        opts = engine.build_profile_options("notebook")
        self.assertEqual(opts.profile, "notebook")
        self.assertTrue(opts.telemetry_full)
        self.assertGreater(len(opts.tweak_ids), 5)

    def test_apply_mode_privacy(self):
        engine = OptimizeEngine()
        opts = OptimizeOptions(optimize_mode="privacy")
        opts = engine.apply_mode(opts)
        self.assertFalse(opts.cleanup)
        self.assertTrue(opts.firewall_block)

    def test_report(self):
        engine = OptimizeEngine()
        opts = engine.build_profile_options("light")
        report = build_report(opts, engine.hardware)
        text = format_report_text(report)
        self.assertIn("Registry:", text)


class TestProfilesIO(unittest.TestCase):
    def test_export_import(self):
        path, _ = export_profile("test_unit", ["tel_allow_lkm"], ["DiagTrack"], [])
        self.assertTrue(os.path.isfile(path))
        data, logs = import_profile(path)
        self.assertEqual(data["name"], "test_unit")
        self.assertIn("tel_allow_lkm", data["tweak_ids"])
        os.remove(path)


class TestServices(unittest.TestCase):
    def test_telemetry_services(self):
        names = get_telemetry_service_names()
        self.assertIn("DiagTrack", names)
        for n in names:
            self.assertTrue(any(s["name"] == n for s in SERVICE_LIST))


if __name__ == "__main__":
    unittest.main()
