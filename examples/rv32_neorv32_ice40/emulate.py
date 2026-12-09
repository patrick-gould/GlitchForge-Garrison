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
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

import garrison
from garrison.attack.target_addr import TargetAddressAttacker
from garrison.fault.insn_skip import InstructionSkipFault
from garrison.hardware.ice40 import ICE40NEORV32

# establish some file and directory paths
script_dir = os.path.dirname(os.path.realpath(__file__))
bin_fp = os.path.join(script_dir, "NEORV32-0opt-level.bin")
# make sure the target program has been compiled
assert os.path.isfile(bin_fp)

# start address will be the entry point to password (skips init stuff we don't care about)
start = 0x1a8
# the target address is super_secret_function
target = 0x180

# init models
hw = ICE40NEORV32()
fault = InstructionSkipFault()
goal = TargetAddressAttacker(target)

# perform analysis
emu = garrison.Emulator(
    bin_fp, hw, fault, goal, start_addr=start, ignore_baseline_crash=True
)
emu.run()
