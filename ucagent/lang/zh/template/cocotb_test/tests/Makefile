# cocotb regression Makefile for {{DUT}}

TOPLEVEL := {{DUT}}
TOPLEVEL_LANG := verilog
SIM ?= icarus

# RTL sources. Add more files if the DUT has dependencies.
VERILOG_SOURCES ?= $(PWD)/../../{{DUT}}/{{DUT}}.v
COCOTB_TOPLEVEL := {{DUT}}
COCOTB_TEST_MODULES := test_{{DUT}}

# Let cocotb import modules from the current tests directory directly.
export PYTHONPATH := $(PWD):$(PYTHONPATH)

ifeq ($(SIM),verilator)
    VERILATOR_ARGS += --trace --trace-struct -Wall -O3
endif

include $(shell cocotb-config --makefiles)/Makefile.sim

wave:
	@if [ -f dump.vcd ]; then gtkwave dump.vcd & \
	elif [ -f waveform.vcd ]; then gtkwave waveform.vcd & \
	else echo "No VCD waveform file found."; fi

.PHONY: wave
