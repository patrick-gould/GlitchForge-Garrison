# Extending Garrison

The `examples` directory provides some nice examples of how to use Garrison with the preexisting 
models, but chances are at some point you're going to want to use your own stuff. This document 
explains how to do so!

## Overview

A Garrison session can be broken down into the following required components:

1. A target software binary.
2. A model for the target hardware.
3. A model of the fault to be simulated.
4. An attack model, which defines whether an attack was successful or not.

The models are implemented as classes in the following directories:

* Hardware Models: `garrison/hardware`
* Fault Models: `garrison/fault`
* Attack Models: `garrison/attack`

Once instantiated, Garrison's emulator follows roughly these steps to perform its analysis:

1. Run an emulation with no faults to get a baseline instruction execution trace.
2. Query the fault model to determine which instructions in the baseline trace should be 
faulted.
3. Based on that response, schedule a bunch of trials that will cover all possible fault 
patterns.
4. In each trial, query the fault and attack models at the appropriate moments in the execution 
to apply the faults and verify whether the attack succeeded or not.

The following subsections provide more details for each component.

## tl;dr: Required Class Functions

If you don't want to read the full document and just need to know which functions each class 
type has to implement, here they are:

**Notes:** Any additional global arguments should be passed by the user to the model's 
`__init__()` class function. You should also consider implementing the `__str__()` function in 
your classes for nicer pretty printing in Garrison's outputs.

### Hardware Model

* `setup(self, bin_fp)`: Called anytime the emulator needs to start a new emulation. Must accept 
a path to a software binary and return a 
[`Qiling`](https://github.com/qilingframework/qiling/blob/a430518ef2026c3fa9d69df5831581b9ac3aa368/qiling/core.py#L35) 
object that's ready to [`run()`](https://docs.qiling.io/en/latest/howto/).

### Fault Model

* `get_fault_addrs(self, trace)`: Called by the emulator to determine which instructions can 
fault, which is used to figure out scheduling. Must accept a trace, which is a list of integer 
virtual addresses, and return an equal length list of `True` and `False` where True denotes that 
the instruction at that trace index can fault.

* `apply_fault(self, ql)`: Called whenever the emulation reaches an instruction that should have 
a fault applied to it. Must accept a 
[`Qiling`](https://github.com/qilingframework/qiling/blob/a430518ef2026c3fa9d69df5831581b9ac3aa368/qiling/core.py#L35) 
object and return a Qiling object (or list of Qiling objects if multiple fault states should be 
evaluated). It can do whatever it wants to the objects to apply the fault (alter register and 
memory values, change the program counter address, etc.).

### Attack Model

* `prepare_run(self, ql)`: Called by the emulator before starting a trial. Must accept a 
[`Qiling`](https://github.com/qilingframework/qiling/blob/a430518ef2026c3fa9d69df5831581b9ac3aa368/qiling/core.py#L35) 
object. No return value is expected. It can do whatever it wants to the object, but usually it 
involves inserting hooks that will allow it to determine whether an attack was successful or 
not.

* `was_successful(self, ql)`: Called by the emulator at the end of each trial. Must accept a
[`Qiling`](https://github.com/qilingframework/qiling/blob/a430518ef2026c3fa9d69df5831581b9ac3aa368/qiling/core.py#L35) 
object and return `True` or `False`, with True meaning that the attack succeeded. It can do 
whatever it wants to the object, which will be at the emulation's final state.

## Step 1: Target Software Binary

This is entirely on you. Your target can be any program that can run in 
[Qiling](https://docs.qiling.io/en/latest/), such as a Linux user program, a router firmware, 
etc. Qiling supports emulating many environments (baremetal, Linux, Windows) and machine 
architectures (x86, ARM, RISC-V). However, depending on what your target software expects from 
the target hardware device, you'll likely need 
to define some extra code hooks, memory regions, or even provide a fake filesystem so Qiling can 
accurately mimic all the expected behaviors. We'll elaborate on this next.

## Step 2: Hardware Model

If your target software is a portable executable (ELF, PE) that performs no I/O and only uses 
memory predefined within its own headers, you can probably get away with something as simple as 
the hardware model `GenericELFBoard` provided in `garrison/hardware/generic_boards.py`.

However, if your target is expecting to interact with some MMIO peripherals to access sensors 
and actuators, or access some hardware-defined memory regions for SRAM, or make system calls to 
an OS Qiling doesn't already provide, etc., *you* have to define these things so Qiling can 
emulate them. This is done during the `setup(self, bin_fp)` call to your hardware model. It must 
accept the path to a program binary and return a Qiling object that's ready to run. You can 
insert whatever hooks, make any memory allocations, or whatever else you need to do to prepare 
the binary for execution. Garrison will call this function multiple times over a session.

## Step 3: Fault Model

This is how we simulate the fault "glitches" to see what would happen. Garrison will first do a 
baseline run with no faults to get the sequence of instructions that normally execute. It will 
then pass this to the `get_fault_addrs(...)` function in your fault model class and expect back 
an equal length list of `True` and `False` elements so it knows which instructions can be 
faulted by your model. If you set an index to `False`, the emulator will not invoke your fault 
model on that address. This is done as a performance optimization to reduce the number of trials 
that have to be emulated and to reduce the number of trapped instructions. Simple models that 
can be applied to any instruction will simply return `[True] * len(trace)`.

For each trial, when the emulation reaches an instruction that should be faulted, the emulator 
will invoke your fault model's `apply_fault(...)` function and hand it a Qiling run that is 
trapped on the instruction to be faulted. Your model can do whatever it needs to do to this 
object to simulate the fault. For example, the instruction skip fault model simply moves the 
program counter to the next instruction. `apply_fault(...)` should return a modified Qiling 
object, or list of modified Qiling objects. These will be hooked by the attack model and ran to 
termination (or timeout) to see whether the attack succeeded.

## Step 4: Attack Model

Whether an attack "succeeded" or "failed" is subjective depending your threat model, which is 
why it has to be captured as its own class. Before each trial where the emulator is going to 
inject a fault, it will invoke the attack model's `prepare_run(...)` function. At the end of 
each trial, it will invoke the `was_successful(...)` function and expect `True` or `False` to be 
returned. Your model can do whatever it needs to do in these functions to track the progress of 
the trial and determine at the end whether the result constitutes a successful attack. For 
example, the `TargetAddressAttacker` class in `garrison/attack/target_addr.py` allows a user to 
specify a list of addresses to reach and avoid. If a *goal* address is reached without executing 
any of the *avoid* addresses, it will report the attack as a success!


## Logging

All classes should use the standard Python `logging` module to keep output neat and organized. 
This is usually as simple as adding to the top of your model Python file:

```python
import logging

log = logging.getLogger(name=__name__)
log.setLevel(logging.INFO)
```

It's good to set a reasonable default level. The user can always change this when they import 
your code.


## Testing

You can run Garrison's regression tests from the repository's root directory like so:

```bash
python ./test/run_tests.py
```

If you add any examples to `examples/` that would make good regression tests, consider adding 
them to `run_tests.py`! All that's required is a Python script that runs and the number of unique 
exploits that are expected to be found. See `run_tests.py` for details.
