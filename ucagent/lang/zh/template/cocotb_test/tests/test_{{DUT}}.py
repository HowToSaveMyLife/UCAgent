import cocotb

from {{DUT}}_api import *


@cocotb.test()
async def test_{{DUT}}_smoke(dut):
    """Single-file cocotb test entry.

    Keep all DUT verification cases in this file. During the early stage this
    file can contain only smoke / contract tests; later stages should extend
    the same file with real functional cases instead of splitting across files.
    """

    env = make_env(dut)
    await api_{{DUT}}_reset(env)
    sample = await api_{{DUT}}_sample(env)

    # Example coverage sample:
    # env.coverage.sample(
    #     fg="FG-API",
    #     fc="FC-RESET-API",
    #     ck="CK-API-RESET-BASIC",
    #     info={"tc": "test_{{DUT}}_smoke"},
    # )

    assert sample is not None

