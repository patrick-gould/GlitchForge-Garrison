# Detailed Usage

At the time of writing, Garrison is used by writing a Python script that initializes each of the 
required models, passes them to `garrison.Emulator()` to create a session, and then calling 
`run()`. A good minimalist example is 
[`examples/rv32_baremetal/emulate.py`](../examples/rv32_baremetal/emulate.py).

The Garrison [`Emulator`](../garrison/emulator/core.py) has many more optional arguments that 
you may find useful for controlling your emulation. Some of particular note:

* `timeout`: Set a maximum execution timeout in seconds. This is important because some fault 
injections may cause the target software to enter an infinite loop.
* `start_addr`: Override the default starting address for the emulation. This is important for 
firmware that do not have a header with a defined entry address or if you want the emulation to 
skip ahead to a particular address.
* `stop_addr`: Automatically stop the emulation if this virtual address is reached. This is also 
important for firmware because some are designed to never halt, so without this argument, every 
run will hit the timeout and the analysis time will become very long.
* `ignore_baseline_crash`: Continue with the analysis even if the baseline execution ended with 
a crash. This is useful when you know there's going to be a crash, such as because the hardware 
is not fully modeled or you're only executing part of the target software, and want Garrison to 
proceed anyway. It is recommended to check the crash log to verify how much of the code executed. 
By default, this flag is set to false, meaning a crash in the baseline will result in an abort.

## JSON Reporting

When a `garrison.Emulator` is created, setting the argument `json_fp` to a filepath will save a
JSON with a lot more data than what's shown in the terminal summary. This is useful for
integrating with other tools and systems.
