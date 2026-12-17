# Sensor values and API mapping

The library converts responses from the CLAGE Home Server API into a flat
dictionary with stable keys. This document describes the meaning, units and
conversions of those values.

The tables describe the mapping returned by the library.

## Status request

### Home Server

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| `version` | `homeserver_version` | API/software version of the Home Server | Text; known versions are passed through, otherwise `unknown` |
| `error` | `homeserver_error` | Home Server error code | Text, e.g. `OK` or `unknown` |
| `time` | `homeserver_time` | Home Server time | UTC timestamp as text |
| `success` | `homeserver_success` | API request succeeded | `True` / `False` |
| `cached` | `homeserver_cached` | Response came from the cache | `True` / `False` |

### Water heater

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| `id` | `heater_id` | Water heater ID | Text |
| `busId` | `heater_busId` | Bus address of the water heater | Number |
| `name` | `heater_name` | Water heater name | Text |
| `connected` | `heater_connected` | Connection status | `True` / `False` |
| `signal` | `heater_signal` | Radio signal value | Raw API value |
| `rssi` | `heater_rssi` | Received signal strength | Raw API value |
| `lqi` | `heater_lqi` | Link quality | Raw API value |

### Device status

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| `setpoint` | `heater_status_setpoint` | Target outlet temperature | `value / 10` in °C |
| `tLimit` | `heater_status_tLimit` | Temperature limit; `0` = off | `value / 10` in °C |
| `tIn` | `heater_status_tIn` | Inlet temperature | `value / 10` in °C |
| `tOut` | `heater_status_tOut` | Outlet temperature | `value / 10` in °C |
| `tP1` … `tP4` | `heater_status_tP1` … `heater_status_tP4` | Temperature presets 1 to 4 | `value / 10` in °C |
| `flow` | `heater_status_flow` | Current water flow | `value / 10` in L/min |
| `flowMax` | `heater_status_flowMax` | Flow limit | `0`/`255` = `Aus`, `253` = `ECO`, `254` = `AUTO`, otherwise `value / 10` in L/min |
| `valvePos` | `heater_status_valvePos` | Valve position | Percent |
| `valveFlags` | `heater_status_valveFlags` | Valve status | Raw API value |
| `power` | `heater_status_power` | Current power consumption (fallback) | see note below |
| `powerActual` | `heater_status_power` | Current power consumption | `value / 10` in kW |
| `powerMax` | `heater_status_powerMax` | Rated power of the device | Device code, see table below |
| `power100` | `heater_status_power100` | Percentage power utilisation | Percent |
| `fillingLeft` | `heater_status_fillingLeft` | Remaining fill level | Raw API value |
| `flags` | `heater_status_flags` | Heating status | Bit field |
| `sysFlags` | `heater_status_sysFlags` | System status | Bit field |
| `error` | `heater_status_error` | Water heater error code | Text, e.g. `OK` or `unknown` |

Power note: If `powerActual` is present, `heater_status_power` is calculated
directly from it (`powerActual / 10` kW). If the field is missing, power is
calculated from `power` and the power factor derived from `powerMax`.

### Rated power (`powerMax` / `POWERMAX_DSX`)

| API code | Rated power |
|---:|---:|
| `0` | `0 kW` |
| `120` | `18 kW` |
| `140` | `21 kW` |
| `160` | `24 kW` |
| `180` | `27 kW` |

## Setup request

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| `swVersion` | `heater_setup_swVersion` | Device software version | Text |
| `serialDevice` | `heater_setup_serialDevice` | Device serial number | Text |
| `serialPowerUnit` | `heater_setup_serialPowerUnit` | Power unit serial number | Text |
| `flowMax` | `heater_setup_flowMax` | Flow limit | Same as `heater_status_flowMax` |
| `loadShedding` | `heater_setup_loadShedding` | Load shedding; `0` = off | Number |
| `scaldProtection` | `heater_setup_scaldProtection` | Scald protection temperature | `value / 10` in °C |
| `sound` | `heater_setup_sound` | Audible signal | Number |
| `fcpAddr` | `heater_setup_fcpAddr` | Internal bus address | Number |
| `powerCosts` | `heater_setup_powerCosts` | Electricity cost | ct/kWh |
| `powerMax` | `heater_setup_powerMax` | Rated power of the device | Device code as `heater_status_powerMax` |
| `calValue` | `heater_setup_calValue` | Internal calibration value | Number |
| `timerPowerOn` | `heater_setup_timerPowerOn` | Heating duration | `value / 60` in minutes |
| `timerLifetime` | `heater_setup_timerLifetime` | Lifetime operating hours | `value / 3600` in hours |
| `timerStandby` | `heater_setup_timerStandby` | Operating hours since the last power failure | `value / 3600` in hours |
| `totalPowerConsumption` | `heater_setup_totalPowerConsumption` | Device lifetime energy counter | `value / 1000` in kWh |
| `totalWaterConsumption` | `heater_setup_totalWaterConsumption` | Device lifetime water counter | Litres |
| `totalTappings` | `heater_setup_totalTappings` | Device lifetime tapping counter | Count |

### Firmware note on device lifetime counters

The device lifetime counters can be unreliable on older firmware. With DSX
Touch firmware 1.0.6, `totalTappings` alternated between `timerPowerOn`
(seconds) and several other changing values, and `totalWaterConsumption`
remained at 64000 litres although new tap logs were recorded. With firmware
2.1.15, both fields matched the recorded consumption totals. The library
returns the device-reported values without firmware-specific filtering.

## Consumption

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| Total consumption (`showTotal=true`) | `usage_time` | Total usage time | `length / 60` in minutes |
| Total consumption (`showTotal=true`) | `consumption_energy` | Total energy consumption | `power / 1000` in kWh |
| Total consumption (`showTotal=true`) | `consumption_water` | Total water consumption | `water / 100` in litres |
| Individual tap logs | `number_of_watertaps` | Number of tap logs returned by the Home Server | Count |

## Individual tap log

The `mapApiLogsResponse` method maps a single tap log:

| API field | Library key | Meaning | Unit / conversion |
|---|---|---|---|
| `id` | `heater_setup_id` | Record index | Number |
| `time` | `heater_setup_time` | End time of the draw | UTC timestamp as text |
| `length` | `heater_setup_length` | Draw duration | Seconds |
| `power` | `heater_setup_power` | Energy demand | `value / 1000` in kWh |
| `water` | `heater_setup_water` | Water used | `value / 100` in litres |
| `cid` | `heater_setup_cid` | Customer-specific ID | Number |

## Other API fields

Fields that are not mapped by the library are currently ignored, including
`resistivity` in the status response and `articleNumber`, `language`,
`powerLimit` in the setup response.

## Setting values

The library provides setters for writable values:

| Method | API field | Input |
|---|---|---|
| `setTemperature(temperature)` | `setpoint` | Target temperature in °C |
| `setFlowMax(value)` | `flowMax` | `AUTO`, `ECO`, `Aus` or a number between 0 and 25 L/min |
| `setScaldProtection(temperature)` | `scaldProtection` | Temperature limit in °C; `0` switches it off |
| `setLoadShedding(enabled)` | `loadShedding` | `True` / `False` |
| `setSound(enabled)` | `sound` | `True` / `False` |

`setTemperature` returns the mapped status response. The other setters return
the mapped setup response. The temperature limit read as `tLimit` in the status
response is written as `scaldProtection` in the setup resource.

## Write credentials

Read operations use the normal `appuser` account. Some firmware versions reject
write operations with this account and require an installation account such as
`appadmin`. Pass `writeUsername` and `writePassword` to the `ClageHomeServer`
constructor to enable this fallback:

```python
client = ClageHomeServer(
    "192.168.0.78",
    "homeserver-id",
    "heater-id",
    "password",
    writeUsername="appadmin",
    writePassword="admin-password",
)
```

Writes first use the normal account, retry with the write account on HTTP 403,
and use the write account for subsequent writes after a successful fallback.
Reads always continue to use the normal account.
