#!/usr/bin/env python
#
# Copyright 2025 Carter Yagemann
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import os
import subprocess
import sys
import unittest


class TestGarrison(unittest.TestCase):
    examples_dir = os.path.join(os.path.dirname(__file__), "../examples")

    test_cases = {
        "armv7_baremetal": {
            "script": "emulate.py",
            "exploits": 2,
        },
        "rv32_baremetal": {
            "script": "emulate.py",
            "exploits": 5,
        },
        "rv32_neorv32_ice40": {
            "script": "emulate.py",
            "exploits": 3,
        },
        "rv32_neorv32_ghdl": {
            "script": "emulate.py",
            "exploits": 3,
        },
    }

    def _run_test(self, case):
        case_opts = self.test_cases[case]
        script = os.path.join(self.examples_dir, case, case_opts["script"])

        # run script
        cmd = [sys.executable, script]
        res = subprocess.run(cmd, capture_output=True, text=True)

        # make sure it exited cleanly
        self.assertEqual(res.returncode, 0)

        # make sure it found the expected number of unique exploits
        num_exploits = None
        for line in res.stderr.split("\n"):
            if "Unique Attacks: " in line:
                num_exploits = int(line.split(" ")[-1])
                break
        self.assertEqual(num_exploits, case_opts["exploits"])

    def test_armv7_baremetal(self):
        self._run_test("armv7_baremetal")

    def test_rv32_baremetal(self):
        self._run_test("rv32_baremetal")

    def test_rv32_neorv32_ice40(self):
        self._run_test("rv32_neorv32_ice40")

    def test_rv32_neorv32_ghdl(self):
        self._run_test("rv32_neorv32_ghdl")


if __name__ == "__main__":
    unittest.main()
