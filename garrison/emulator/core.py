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

import json
import logging
import os
import shutil
import sys
from datetime import datetime
from optparse import OptionParser

import qiling
from qiling.const import QL_ARCH, QL_OS
from tqdm import trange
from tqdm.contrib.logging import logging_redirect_tqdm

from .crash import write_crash_report

log = logging.getLogger(name=__name__)


class Emulator(object):
    status_silent = "SILENT"
    status_crash = "CRASH"
    status_success = "ATTACK_SUCCESS"

    def __init__(
        self,
        bin_fp,
        hardware,
        fault,
        attack,
        json_fp=None,
        timeout=None,
        start_addr=None,
        stop_addr=None,
        ignore_baseline_crash=False,
        logging=logging.INFO,
    ):
        """Main emulator class.
        Keyword Arguments:
        bin_fp: Path to binary to be loaded.
        hardware: A hardware model for the emulation.
        fault: A fault model for the emulation.
        attack: An attacker model for the emulation.
        json_fp: Save report as JSON file to provided filepath.
        timeout: Timeout (in seconds) before moving onto next run.
        start_addr: Optional override for starting address.
        stop_addr: Optional address to halt emulation at if reached.
        ignore_baseline_crash: Proceed with the analysis, even if the baseline run crashed.
        logging: Python logging level
        """
        # init models
        self.bin_fp = bin_fp
        self.hardware = hardware
        self.fault = fault
        self.attack = attack

        # init private variables
        self.json_fp = json_fp
        if not timeout is None:
            self.timeout = int(timeout * 1000000)  # microseconds
        else:
            self.timeout = None
        self.start_addr = start_addr
        self.stop_addr = stop_addr
        self.baseline_trace = list()
        self.faultable_trace = list()
        self.outcomes = list()

        # configure logging
        self.setup_logging(logging)

        self.ignore_baseline_crash = ignore_baseline_crash

    def _single_run(self, fault_addr):
        # get ready for next fault pattern
        ql = self.hardware.setup(self.bin_fp)

        # setup hooks and run until just after faults have been injected
        # (remember that faults can cause crashes or infinite loops, be prepared!)
        ql.hook_address(self.next_fault_state, fault_addr)
        emu_result = self._ql_run(ql, self.start_addr)

        # At this point in the emulation, we have either crashed or self._faulted_states
        # has been populated by the fault model with one or more faulted Qiling sessions.
        # We now want to apply the attack model and run them to completion and then check
        # for successful attacks.
        if not emu_result == self.status_crash:
            for ql in self._faulted_states:
                # next_fault_state halted the emulation, so we have to save/restore
                ss = self._ql_save(ql)
                ql = self.hardware.setup(self.bin_fp)
                ql.restore(ss)

                # apply attack model
                self.attack.prepare_run(ql)

                # run!
                emu_result = self._ql_run(ql, ql.arch.regs.arch_pc)

                if self.attack.was_successful(ql):
                    return (fault_addr, self.status_success)

        return (fault_addr, emu_result)

    def run(self):
        """Start the emulation."""
        # initialize the hardware model and snapshot the init state
        ql = self.hardware.setup(self.bin_fp)

        # get a baseline execution trace
        baseline_start_time = datetime.now()
        try:
            self.baseline_run(ql)
        except Exception as ex:
            log.error("Baseline run failed! (%s)" % str(ex))
            ofp = write_crash_report(ql, self.baseline_trace, ex)
            log.error("Crashing execution trace written to: %s" % ofp)
            if self.ignore_baseline_crash:
                log.warning("Ignore baseline crash enabled, continuing anyway...")
            else:
                return
        baseline_runtime = datetime.now() - baseline_start_time

        log.info("Baseline: %d instructions" % len(self.baseline_trace))
        log.info(" Runtime: %s" % str(baseline_runtime))

        # if user didn't specify timeout, we'll set it to baseline + 50%
        if self.timeout is None:
            self.timeout = int(baseline_runtime.total_seconds() * 1000000 * 1.5)
        log.info(" Timeout: %d μs" % self.timeout)

        # query fault model for which steps in the execution should be faulted
        self.faultable_trace = self.fault.get_fault_addrs(self.baseline_trace)
        assert len(self.faultable_trace) == len(self.baseline_trace)

        # we're ready to start faulting!
        log.info("Ready to get faulty 🤨")

        # the guide helps us track which address we need to fault next
        # (we only need to track addresses on which faults can occur)
        guide = [g[0] for g in zip(self.baseline_trace, self.faultable_trace) if g[1]]
        # we only test each instruction once, which is fast but incurs false negatives
        guide = list(set(guide))

        # main analysis loop
        with logging_redirect_tqdm():
            for g_idx in trange(len(guide)):
                fault_addr = guide[g_idx]
                _, emu_result = self._single_run(fault_addr)
                self._append_outcome(self.start_addr, [fault_addr], emu_result)

        # final reporting and cleanup
        self.print_summary()
        if isinstance(self.json_fp, str):
            self.save_report()

    def next_fault_state(self, ql):
        # We haven't injected any faults yet, so this is our furthest clean state!
        curr_addr = ql.arch.regs.arch_pc

        log.debug("Applying fault at address: %#x" % curr_addr)
        qls = self.fault.apply_fault(ql)
        if not isinstance(qls, list):
            qls = [qls]

        self._faulted_states = qls
        ql.emu_stop()

    def baseline_run(self, ql):
        """Run the emulation with no faulting and return an execution trace."""
        self.baseline_trace = []

        hook = ql.hook_code(self._baseline_insn_cb)

        log.info("Starting baseline run")
        ql.run(begin=self.start_addr, end=self.stop_addr)

    def _baseline_insn_cb(self, ql, address, size):
        code_bytes = ql.mem.read(address, size)
        log.debug("Baseline Trace: %#x: %s" % (address, code_bytes.hex()))

        self.baseline_trace.append(address)

    def setup_logging(self, level):
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(levelname)7s | %(asctime)-15s | %(message)s")
        )
        logging.getLogger().addHandler(handler)

        log.setLevel(level)

    def _ql_save(self, ql):
        """Qiling doesn't save full context by default, which is what we want!"""
        has_fd = ql.os.type != QL_OS.BLOB

        return ql.save(
            reg=True, mem=True, fd=has_fd, cpu_context=True, os=True, loader=True
        )

    def _ql_run(self, ql, start_addr=None):
        if (
            isinstance(start_addr, int)
            and ql.arch.type == QL_ARCH.ARM
            and ql.arch.is_thumb
        ):
            start_addr = start_addr | 1

        try:
            ql.run(begin=start_addr, end=self.stop_addr, timeout=self.timeout)
        except KeyboardInterrupt as ex:
            log.warning("Keyboard interrupt")
            raise ex
        except Exception as ex:
            log.debug("Program crash @ %#x: %s" % (ql.arch.regs.arch_pc, str(ex)))
            return self.status_crash

        return self.status_silent

    def _append_outcome(self, start_addr, fault_pattern, result):
        self.outcomes.append(
            {
                "start_address": start_addr,
                "fault_pattern": fault_pattern,
                "result": result,
            }
        )

    def print_summary(self):
        # deduplicate fault patterns
        patterns = [
            o["fault_pattern"]
            for o in self.outcomes
            if o["result"] == self.status_success
        ]
        pat_keys = set()
        uniq_pat = list()
        for pattern in patterns:
            if not str(pattern) in pat_keys:
                pat_keys.add(str(pattern))
                uniq_pat.append(pattern)

        log.info("===== SUMMARY OF RESULTS =====")
        log.info("Analyzed binary: %s" % os.path.basename(self.bin_fp))
        log.info("       Hardware: %s" % str(self.hardware))
        log.info("    Fault Model: %s" % str(self.fault))
        log.info("   Attack Model: %s" % str(self.attack))
        log.info("-----------------------")
        log.info(" Unique Attacks: %d" % len(uniq_pat))
        log.info("-----------------------")
        log.info("Exploitable Patterns:")
        for pat in uniq_pat:
            log.info("    %s" % ",".join([hex(a) for a in pat]))
        log.info("-----------------------")

    def save_report(self):
        log.info("Saving report to: %s" % self.json_fp)

        report = {
            "baseline_trace": self.baseline_trace,
            "outcomes": self.outcomes,
        }

        with open(self.json_fp, "w") as ofile:
            ofile.write(json.dumps(report))
