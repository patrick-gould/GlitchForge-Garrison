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
import logging

from qiling.const import QL_ARCH

log = logging.getLogger(name=__name__)
log.setLevel(logging.INFO)


class InstructionSkipFault(object):
    """A fault model for transient instruction skip"""

    def __init__(self):
        pass

    def get_fault_addrs(self, trace):
        """Required function that takes an execution trace and returns a list of Booleans
        indicating whether that instruction is faultable or not.

        For this fault model, any instruction can be skipped.
        """
        return [True] * len(trace)

    def apply_fault(self, ql):
        """Required function that accepts a Qiling state and returns one or more Qiling states
        with faults injected into them."""
        # get size of next instruction
        md = ql.arch.disassembler
        curr_addr = ql.arch.regs.arch_pc
        buf = ql.mem.read(curr_addr, 16)
        insns = md.disasm(buf, curr_addr)
        next_insn_size = next(insns).size

        # compute next instruction address
        if ql.arch.type == QL_ARCH.ARM and ql.arch.is_thumb:
            next_pc = (curr_addr + next_insn_size) | 1
        else:
            next_pc = curr_addr + next_insn_size

        # move PC to next instruction
        log.debug("Applying instruction skip at %#x => %#x" % (curr_addr, next_pc))
        ql.arch.regs.arch_pc = next_pc

        return ql

    def __str__(self):
        """Optional name for pretty printing in the final summary"""
        return "InstructionSkipFault"
