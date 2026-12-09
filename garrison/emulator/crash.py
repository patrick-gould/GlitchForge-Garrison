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
import gzip
import logging
import tempfile

log = logging.getLogger(name=__name__)


def write_crash_report(ql, trace, ex):
    """Write a crash report and return the resulting filepath.

    Keyword Arguments:
    ql: The Qiling instance that crashed.
    trace: A list of virtual addresses representing an execution trace.
    ex: The exception that was raised at the time of the crash.

    Returns:
    The filepath that the report was written to.
    """
    ofd, ofp = tempfile.mkstemp(prefix="garrison_crash_", suffix=".log.gz")
    md = ql.arch.disassembler
    with gzip.open(ofp, "wt") as log_file:
        for addr in trace:
            buf = ql.mem.read(addr, 16)
            insns = md.disasm(buf, addr)
            i = next(insns)

            log_file.write("%#x: %s %s\n" % (i.address, i.mnemonic, i.op_str))

        log_file.write("-----\n%s\n-----\n" % str(ex))

        max_reg_name_len = max([len(x) for x in ql.arch.regs.register_mapping])

        for reg_name in ql.arch.regs.register_mapping:
            reg_val = ql.arch.regs.read(reg_name)
            log_file.write("%s: %x\n" % (reg_name.rjust(max_reg_name_len), reg_val))

    return ofp
