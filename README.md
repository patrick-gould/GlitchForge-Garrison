This is a copy of the private Garrison Repo used in the GlitchForge paper. We made it separate here so that the exact version is available for those wanting to replicate our results.

# Garrison

<p align="center">
    <img width="256" height="256" src="docs/images/logo.png" />
</p>

## Setup

1. Run: `pip install -r requirements.txt`

## Usage

Garrison is a simulator that exhaustively finds all the exploitable fault injection attacks for a 
particular combination of hardware, software, fault model, and attack model.

As implied, the things needed to run a Garrison session are:

1. A target software binary.
2. A model for the target hardware.
3. An ISA level model of the fault to be simulated.
4. An attack model, which defines whether an attack was successful or not.

The fastest way to learn Garrison is to look at an example in the `examples` directory. A good 
basic starter is `examples/rv32_baremetal`.

Please see [docs/extend.md](docs/extend.md) for more details on how to extend Garrison with your 
own models. Additional usage documentation is provided in [docs/usage.md](docs/usage.md).

## Example

```text
$ ./examples/rv32_baremetal/emulate.py
   INFO | 2025-05-09 16:03:44,198 | Starting baseline run
   INFO | 2025-05-09 16:03:44,208 | Baseline: 1093 instructions
   INFO | 2025-05-09 16:03:44,208 | Ready to get faulty 🤨
   INFO | 2025-05-09 16:03:48,026 | 🎉 Successful fault injection attack! 🎉
[...]
   INFO | 2025-05-09 16:03:50,888 | 🎉 Successful fault injection attack! 🎉
   INFO | 2025-05-09 16:03:53,492 | ===== SUMMARY OF RESULTS =====
   INFO | 2025-05-09 16:03:53,492 | Analyzed binary: program
   INFO | 2025-05-09 16:03:53,492 |        Hardware: RV32ExampleBoard
   INFO | 2025-05-09 16:03:53,492 |     Fault Model: InstructionSkipFault
   INFO | 2025-05-09 16:03:53,492 |    Attack Model: TargetAddressAttacker[0x1016c]
   INFO | 2025-05-09 16:03:53,492 | -----------------------
   INFO | 2025-05-09 16:03:53,492 |  Unique Attacks: 5
   INFO | 2025-05-09 16:03:53,492 | -----------------------
   INFO | 2025-05-09 16:03:53,492 | Exploitable Patterns:
   INFO | 2025-05-09 16:03:53,492 |     0x1016a
   INFO | 2025-05-09 16:03:53,492 |     0x10246
   INFO | 2025-05-09 16:03:53,492 |     0x1024c
   INFO | 2025-05-09 16:03:53,492 |     0x10250
   INFO | 2025-05-09 16:03:53,492 |     0x10254
   INFO | 2025-05-09 16:03:53,492 | -----------------------
```
