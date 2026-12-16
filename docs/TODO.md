# Todo – clage_homeserver

- API mapping: evaluate `powerActual`, keep fallback
- API mapping: convert `powerMax` code to kW
- API mapping: add `tLimit`
- API mapping: `flowMax` special values (0/255, 253, 254)
- Setup mapping: `loadShedding`, `flowMax`, `powerMax`
- Tests: mapper (`powerActual`, `powerMax`, `flowMax`, `tLimit`, error codes, setup, logs)
- Tests: client (constructor, HTTP/JSON errors, consumption, `setTemperature`)
- Version bump 0.1.18
- pytest configuration and test extra
- CI: Python 3.14 and pytest
- Publish workflows and helper scripts
- Tooling switch `pip` → `uv`
- Sensor value documentation in `docs/sensors.md`
- Test run and diff
