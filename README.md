# bldc-24v-controller

A 24V, 10A three-phase BLDC/PMSM motor controller using an STM32G431,
a TI DRV8320H gate driver, six external 60V MOSFETs and field-oriented control.

**Status:** requirements only. There is no schematic, layout or verification
yet, and nothing has been built or tested. The current and thermal ratings are
targets, not validated capabilities.

## Layout

| Path                   | Contents                                              |
| ---------------------- | ----------------------------------------------------- |
| `docs/REQUIREMENTS.md` | the engineering requirements, decisions and open questions |

`research/parts/`, `hardware/` (KiCad project), `calc/`, `sim/`,
`manufacturing/` and `docs/DECISIONS.md` will be added as the work starts.
