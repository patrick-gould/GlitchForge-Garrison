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

import qiling
from qiling.const import QL_ARCH, QL_ENDIAN, QL_OS, QL_VERBOSE
from unicorn.unicorn_const import UC_PROT_ALL, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE


class ICE40NEORV32(object):
    """A small FPGA commonly included in ChipWhisperer kits flashed with a NEORV32 soft core
    (32-bit RISC-V)"""

    def __init__(self):
        """Required function, do any initialization here."""
        self.bin_fp = None
        self.ql = None
        self.ql_profile = os.path.join(
            os.path.dirname(os.path.realpath(__file__)), "ice40.ql"
        )
        assert os.path.isfile(self.ql_profile)

    def setup(self, bin_fp):
        """Required function, must accept a path to a binary and return an initialized
        Qiling session. This is also the place to add any simulation hooks for MMIO, etc.
        """
        self.bin_fp = bin_fp

        with open(bin_fp, "rb") as ifile:
            bin_code = ifile.read()

        self.ql = qiling.Qiling(
            code=bin_code,
            archtype=QL_ARCH.RISCV,
            ostype=QL_OS.BLOB,
            endian=QL_ENDIAN.EL,
            profile=self.ql_profile,
            verbose=QL_VERBOSE.DISABLED,
        )

        # initialize memory (see neorv32.ld in chipwhisperer repo)
        # [rom]: allocated by Qiling automatically based on ice40.ql config
        self.ql.mem.map(0x80000000, 0x10000, UC_PROT_ALL, "[ram]")
        # [smc]: unused by chipwhisperer
        self.ql.mem.map(0xFFFFF000, 0x1000, UC_PROT_READ | UC_PROT_WRITE, "[iodev]")

        return self.ql

    def __str__(self):
        """Optional name for pretty printing in the final summary."""
        return "ICE40-NEORV32[%s]" % os.path.basename(self.bin_fp)
