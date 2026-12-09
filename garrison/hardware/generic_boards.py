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
from qiling.const import QL_ARCH, QL_OS, QL_VERBOSE


class GenericELFBoard(object):
    """A completely hypothetical dev board that runs baremetal ELFs of no particular
    architecture, mostly for illustrative purposes."""

    def __init__(self):
        """Required function, do any initialization here."""
        self.bin_fp = None
        self.ql = None

    def setup(self, bin_fp):
        """Required function, must accept a path to a binary and return an initialized
        Qiling session. This is also the place to add any simulation hooks for MMIO, etc.
        """
        self.bin_fp = bin_fp
        self.ql = qiling.Qiling([self.bin_fp], verbose=QL_VERBOSE.DISABLED)

        return self.ql

    def __str__(self):
        """Optional name for pretty printing in the final summary."""
        return "GenericELFBoard[%s]" % os.path.basename(self.bin_fp)
