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

log = logging.getLogger(name=__name__)
log.setLevel(logging.INFO)


class TargetAddressAttacker(object):
    """An attacker that is trying to reach certain addresses while avoiding others."""

    def __init__(self, goals, avoids=None):
        """Takes a list of addresses to target and (optionally) to avoid."""
        if isinstance(goals, int):
            self.goals = [goals]
        else:
            self.goals = goals

        if isinstance(avoids, int):
            self.avoids = [avoids]
        else:
            self.avoids = avoids

        # tracks whether a goal was reached
        self.success = False

    def prepare_run(self, ql):
        """Required function that takes a Qiling instance and does whatever is needed to prepare
        for the next emulation run.

        In this case, we're going to apply hooks to the addresses that our attacker is trying to
        reach (and optionally avoid).
        """
        self.success = False

        for goal in self.goals:
            ql.hook_address(self.hook_success, goal)

        if not self.avoids is None:
            for avoid in self.avoids:
                ql.hook_address(self.hook_fail, avoid)

    def was_successful(self, ql):
        """Required function that reports to the Emulator whether this run was a successful
        attack or not."""
        return self.success

    def __str__(self):
        """Optional name for pretty printing in the final summary"""
        name = "TargetAddressAttacker"
        if len(self.goals) == 1:
            name += "[%#x]" % self.goals[0]
        return name

    def hook_success(self, ql):
        log.info("🎉 Successful fault injection attack! 🎉")
        self.success = True
        ql.emu_stop()

    def hook_fail(self, ql):
        log.info("Reached avoid address, attack has failed")
        ql.emu_stop()
