from copy import deepcopy
from unittest import TestCase

from clage_homeserver import ClageHomeServerMapper


SAMPLE_API_STATUS_RESPONSE = {
    "version": "1.4",
    "error": 0,
    "time": 1631263211,
    "success": True,
    "cached": True,
    "devices": [
        {
            "id": "2049DB0CD7",
            "busId": 1,
            "name": "",
            "connected": True,
            "signal": -72,
            "rssi": 0,
            "lqi": 0,
            "status": {
                "setpoint": 600,
                "tLimit": 0,
                "tIn": 229,
                "tOut": 188,
                "tP1": 0,
                "tP2": 0,
                "tP3": 0,
                "tP4": 0,
                "flow": 0,
                "flowMax": 250,
                "valvePos": 34,
                "valveFlags": 0,
                "power": 0,
                "powerMax": 140,
                "power100": 0,
                "fillingLeft": 0,
                "flags": 1,
                "sysFlags": 0,
                "error": 0,
            },
        }
    ],
}

SAMPLE_API_SETUP_RESPONSE = {
    "version": "1.4",
    "error": 0,
    "time": 1631263211,
    "success": True,
    "devices": [
        {
            "id": "2049DB0CD7",
            "setup": {
                "swVersion": "1.0.6",
                "serialDevice": "520343-005563",
                "serialPowerUnit": "",
                "flowMax": 254,
                "loadShedding": 0,
                "scaldProtection": 420,
                "sound": 1,
                "fcpAddr": 0,
                "powerCosts": 25,
                "powerMax": 140,
                "calValue": 2737,
                "timerPowerOn": 2888280,
                "timerLifetime": 177081780,
                "timerStandby": 283020,
                "totalPowerConsumption": 323762,
                "totalWaterConsumption": 23329,
                "totalTappings": 14450,
            },
        }
    ],
}

SAMPLE_API_LOGS_RESPONSE = {
    "version": "1.4",
    "error": 0,
    "time": 1631263211,
    "success": True,
    "devices": [
        {
            "id": "2049DB0CD7",
            "logs": [
                {
                    "id": 1,
                    "time": 1631263000,
                    "length": 120,
                    "power": 3000,
                    "water": 500,
                    "cid": 1,
                }
            ],
        }
    ],
}


class TestClageHomeServerMapper(TestCase):
    def setUp(self):
        self.mapper = ClageHomeServerMapper()

    def status_response(self, **status_overrides):
        response = deepcopy(SAMPLE_API_STATUS_RESPONSE)
        response["devices"][0]["status"].update(status_overrides)
        return response

    def test_map_homeserver_version(self):
        with self.subTest(version="1.4"):
            self.assertEqual(
                self.mapper.mapApiStatusResponse(SAMPLE_API_STATUS_RESPONSE)[
                    "homeserver_version"
                ],
                "1.4",
            )
        with self.subTest(version="unknown"):
            response = deepcopy(SAMPLE_API_STATUS_RESPONSE)
            response["version"] = "1.xxx"
            self.assertEqual(
                self.mapper.mapApiStatusResponse(response)["homeserver_version"],
                "unknown",
            )

    def test_map_homeserver_error_codes(self):
        expected = {
            0: "OK",
            1: "Known, but not documented",
            3: "Known, but not documented",
            8: "Known, but not documented",
            10: "Known, but not documented",
            999: "unknown",
        }
        for error_code, error_text in expected.items():
            with self.subTest(error_code=error_code):
                response = deepcopy(SAMPLE_API_STATUS_RESPONSE)
                response["error"] = error_code
                self.assertEqual(
                    self.mapper.mapApiStatusResponse(response)["homeserver_error"],
                    error_text,
                )

    def test_map_homeserver_flags_and_time(self):
        result = self.mapper.mapApiStatusResponse(SAMPLE_API_STATUS_RESPONSE)
        self.assertTrue(result["homeserver_success"])
        self.assertTrue(result["homeserver_cached"])
        self.assertEqual(result["homeserver_time"], "2021-09-10 08:40:11+00:00")

    def test_map_heater_fields(self):
        result = self.mapper.mapApiStatusResponse(SAMPLE_API_STATUS_RESPONSE)
        self.assertEqual(result["heater_id"], "2049DB0CD7")
        self.assertEqual(result["heater_busId"], 1)
        self.assertEqual(result["heater_name"], "")
        self.assertTrue(result["heater_connected"])
        self.assertEqual(result["heater_signal"], -72)
        self.assertEqual(result["heater_rssi"], 0)
        self.assertEqual(result["heater_lqi"], 0)

    def test_map_status_temperatures(self):
        result = self.mapper.mapApiStatusResponse(self.status_response(tLimit=550))
        self.assertEqual(result["heater_status_setpoint"], 60.0)
        self.assertEqual(result["heater_status_tLimit"], 55.0)
        self.assertEqual(result["heater_status_tIn"], 22.9)
        self.assertEqual(result["heater_status_tOut"], 18.8)

    def test_map_status_setpoint_and_presets(self):
        result = self.mapper.mapApiStatusResponse(
            self.status_response(setpoint=333, tP1=350, tP2=380, tP3=420, tP4=480)
        )
        self.assertEqual(result["heater_status_setpoint"], 33.3)
        self.assertEqual(result["heater_status_tP1"], 35.0)
        self.assertEqual(result["heater_status_tP2"], 38.0)
        self.assertEqual(result["heater_status_tP3"], 42.0)
        self.assertEqual(result["heater_status_tP4"], 48.0)

    def test_map_flow(self):
        result = self.mapper.mapApiStatusResponse(self.status_response(flow=58))
        self.assertEqual(result["heater_status_flow"], 5.8)

    def test_map_flow_max_modes(self):
        expected = {
            0: "Aus",
            253: "ECO",
            254: "AUTO",
            255: "Aus",
            250: 25.0,
        }
        for api_value, expected_value in expected.items():
            with self.subTest(api_value=api_value):
                result = self.mapper.mapApiStatusResponse(
                    self.status_response(flowMax=api_value)
                )
                self.assertEqual(result["heater_status_flowMax"], expected_value)

    def test_map_current_power_from_power_actual(self):
        result = self.mapper.mapApiStatusResponse(
            self.status_response(power=96, powerMax=140, powerActual=154)
        )
        self.assertEqual(result["heater_status_power"], 15.4)

    def test_map_current_power_fallback(self):
        result = self.mapper.mapApiStatusResponse(
            self.status_response(power=96, powerMax=140)
        )
        self.assertEqual(result["heater_status_power"], 14.4)

    def test_map_power_max_codes(self):
        expected = {0: 0.0, 120: 18.0, 140: 21.0, 160: 24.0, 180: 27.0}
        for api_value, expected_value in expected.items():
            with self.subTest(api_value=api_value):
                result = self.mapper.mapApiStatusResponse(
                    self.status_response(powerMax=api_value)
                )
                self.assertEqual(result["heater_status_powerMax"], expected_value)

    def test_map_unknown_power_max_code(self):
        result = self.mapper.mapApiStatusResponse(
            self.status_response(power=96, powerMax=99)
        )
        self.assertIsNone(result["heater_status_powerMax"])
        self.assertEqual(result["heater_status_power"], 0.0)

    def test_map_power100(self):
        result = self.mapper.mapApiStatusResponse(
            self.status_response(power100=75)
        )
        self.assertEqual(result["heater_status_power100"], 75.0)

    def test_map_status_missing_devices(self):
        self.assertEqual(
            self.mapper.mapApiStatusResponse({"version": "1.4"}), {}
        )
        self.assertEqual(
            self.mapper.mapApiStatusResponse({"devices": []}), {}
        )

    def test_map_setup_response(self):
        result = self.mapper.mapApiSetupResponse(SAMPLE_API_SETUP_RESPONSE)
        self.assertEqual(result["heater_setup_swVersion"], "1.0.6")
        self.assertEqual(result["heater_setup_serialDevice"], "520343-005563")
        self.assertEqual(result["heater_setup_serialPowerUnit"], "")
        self.assertEqual(result["heater_setup_flowMax"], "AUTO")
        self.assertEqual(result["heater_setup_loadShedding"], 0.0)
        self.assertEqual(result["heater_setup_scaldProtection"], 42.0)
        self.assertEqual(result["heater_setup_sound"], 1)
        self.assertEqual(result["heater_setup_fcpAddr"], 0)
        self.assertEqual(result["heater_setup_powerCosts"], 25.0)
        self.assertEqual(result["heater_setup_powerMax"], 21.0)
        self.assertEqual(result["heater_setup_calValue"], 2737.0)
        self.assertEqual(result["heater_setup_timerPowerOn"], 48138.0)
        self.assertEqual(result["heater_setup_timerLifetime"], 49189.0)
        self.assertEqual(result["heater_setup_timerStandby"], 78.6)
        self.assertEqual(result["heater_setup_totalPowerConsumption"], 323.76)
        self.assertEqual(result["heater_setup_totalWaterConsumption"], 23329.0)
        self.assertEqual(result["heater_setup_totalTappings"], 14450)

    def test_map_setup_flow_max_numeric(self):
        response = deepcopy(SAMPLE_API_SETUP_RESPONSE)
        response["devices"][0]["setup"]["flowMax"] = 250
        result = self.mapper.mapApiSetupResponse(response)
        self.assertEqual(result["heater_setup_flowMax"], 25.0)

    def test_map_setup_missing_total_counters(self):
        response = deepcopy(SAMPLE_API_SETUP_RESPONSE)
        del response["devices"][0]["setup"]["totalPowerConsumption"]
        del response["devices"][0]["setup"]["totalWaterConsumption"]
        del response["devices"][0]["setup"]["totalTappings"]
        result = self.mapper.mapApiSetupResponse(response)
        self.assertIsNone(result["heater_setup_totalPowerConsumption"])
        self.assertIsNone(result["heater_setup_totalWaterConsumption"])
        self.assertIsNone(result["heater_setup_totalTappings"])

    def test_map_setup_missing_setup(self):
        response = deepcopy(SAMPLE_API_SETUP_RESPONSE)
        del response["devices"][0]["setup"]
        self.assertEqual(self.mapper.mapApiSetupResponse(response), {})

    def test_map_logs_response(self):
        result = self.mapper.mapApiLogsResponse(SAMPLE_API_LOGS_RESPONSE)
        self.assertEqual(result["heater_setup_id"], 1.0)
        self.assertEqual(result["heater_setup_time"], "2021-09-10 08:36:40+00:00")
        self.assertEqual(result["heater_setup_length"], 120.0)
        self.assertEqual(result["heater_setup_power"], 3.0)
        self.assertEqual(result["heater_setup_water"], 5.0)
        self.assertEqual(result["heater_setup_cid"], 1.0)

    def test_map_logs_missing_logs(self):
        response = deepcopy(SAMPLE_API_LOGS_RESPONSE)
        response["devices"][0]["logs"] = []
        self.assertEqual(self.mapper.mapApiLogsResponse(response), {})
        self.assertEqual(self.mapper.mapApiLogsResponse({"devices": []}), {})
