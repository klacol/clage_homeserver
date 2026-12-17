import json
from copy import deepcopy
from unittest import TestCase, mock

import requests

from clage_homeserver import ClageHomeServer, ClageHomeServerMapper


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
            "name": "NameOfMyHeater",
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

SAMPLE_REQUEST_STATUS_RESPONSE = {
    "homeserver_version": "1.4",
    "homeserver_error": "OK",
    "homeserver_time": "2021-09-10 08:40:11+00:00",
    "homeserver_success": True,
    "homeserver_cached": True,
    "heater_id": "2049DB0CD7",
    "heater_busId": 1,
    "heater_name": "NameOfMyHeater",
    "heater_connected": True,
    "heater_signal": -72,
    "heater_rssi": 0,
    "heater_lqi": 0,
    "heater_status_setpoint": 60.0,
    "heater_status_tLimit": 0.0,
    "heater_status_tIn": 22.9,
    "heater_status_tOut": 18.8,
    "heater_status_tP1": 0.0,
    "heater_status_tP2": 0.0,
    "heater_status_tP3": 0.0,
    "heater_status_tP4": 0.0,
    "heater_status_flow": 0.0,
    "heater_status_flowMax": 25.0,
    "heater_status_valvePos": 34,
    "heater_status_valveFlags": 0,
    "heater_status_power": 0.0,
    "heater_status_powerMax": 21.0,
    "heater_status_power100": 0.0,
    "heater_status_fillingLeft": 0,
    "heater_status_flags": 1,
    "heater_status_sysFlags": 0,
    "heater_status_error": "OK",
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
                },
                {
                    "id": 2,
                    "time": 1631263200,
                    "length": 60,
                    "power": 1500,
                    "water": 250,
                    "cid": 1,
                },
            ],
        }
    ],
}

SAMPLE_API_TOTALS_RESPONSE = {
    "version": "1.4",
    "error": 0,
    "time": 1631263211,
    "success": True,
    "devices": [
        {
            "id": "2049DB0CD7",
            "logs": [{"length": 180, "power": 4500, "water": 750}],
        }
    ],
}

STATUS_URL = "https://192.168.0.78/devices/status/2049DB0CD7"
SETUP_URL = "https://192.168.0.78/devices/setup/2049DB0CD7"
SETPOINT_URL = "https://192.168.0.78/devices/setpoint/2049DB0CD7"
LOGS_URL = "https://192.168.0.78/devices/logs/2049DB0CD7"
TOTALS_URL = "https://192.168.0.78/devices/logs?showTotal=true"
DEVICES_URL = "https://192.168.0.78/devices"


class MockResponse:
    def __init__(self, response, status_code=200, json_error=None):
        self._response = response
        self.status_code = status_code
        self._json_error = json_error

    def json(self):
        if self._json_error is not None:
            raise self._json_error
        return self._response


def mocked_request_get(*args, **kwargs):
    url = args[0] if args else kwargs.get("url", "")
    if url == STATUS_URL:
        return MockResponse(deepcopy(SAMPLE_API_STATUS_RESPONSE))
    if url == SETUP_URL:
        return MockResponse(deepcopy(SAMPLE_API_SETUP_RESPONSE))
    if url == LOGS_URL:
        return MockResponse(deepcopy(SAMPLE_API_LOGS_RESPONSE))
    if url == TOTALS_URL:
        return MockResponse(deepcopy(SAMPLE_API_TOTALS_RESPONSE))
    if url == DEVICES_URL:
        return MockResponse(
            {
                "version": "1.4",
                "devices": deepcopy(SAMPLE_API_STATUS_RESPONSE["devices"]),
            }
        )
    return MockResponse(None, status_code=404)


def mocked_request_put(*args, **kwargs):
    url = kwargs.get("url") or (args[0] if args else "")
    if url == SETPOINT_URL:
        return MockResponse(deepcopy(SAMPLE_API_STATUS_RESPONSE))
    if url == SETUP_URL:
        return MockResponse(deepcopy(SAMPLE_API_SETUP_RESPONSE))
    return MockResponse(None, status_code=404)


def helper_create_instance_without_host():
    return ClageHomeServer(None, None, None, "")


class TestClageHomeserver(TestCase):
    TestCase.maxDiff = None

    def setUp(self):
        self.homeserver = ClageHomeServer(
            "192.168.0.78", "F8F005DB0CD7", "2049DB0CD7", ""
        )

    def test_create_without_host(self):
        self.assertRaises(ValueError, helper_create_instance_without_host)

    def test_create_with_host(self):
        self.assertIsNotNone(self.homeserver)
        self.assertEqual(self.homeserver.username, "appuser")
        self.assertEqual(self.homeserver.password, "smart")

    def test_create_requires_ip_homeserver_and_heater_id(self):
        for field, value in (
            ("ipAddress", None),
            ("ipAddress", ""),
            ("homeserverId", None),
            ("homeserverId", ""),
            ("heaterId", None),
            ("heaterId", ""),
        ):
            with self.subTest(field=field, value=value):
                arguments = {
                    "ipAddress": "192.168.0.78",
                    "homeserverId": "F8F005DB0CD7",
                    "heaterId": "2049DB0CD7",
                    "password": "",
                }
                arguments[field] = value
                with self.assertRaises(ValueError):
                    ClageHomeServer(**arguments)

    def test_keeps_explicit_password(self):
        homeserver = ClageHomeServer(
            "192.168.0.78", "F8F005DB0CD7", "2049DB0CD7", "secret"
        )
        self.assertEqual(homeserver.password, "secret")

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestStatus(self, mock_get):
        status = self.homeserver.requestStatus()
        self.assertEqual(SAMPLE_REQUEST_STATUS_RESPONSE, status)

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestStatus_unavailable(self, mock_get):
        homeserver = ClageHomeServer(
            "192.168.0.78", "F8F005DB0CD7", "UNKNOWN_ID", ""
        )
        self.assertEqual({}, homeserver.requestStatus())

    @mock.patch(
        "requests.get", side_effect=requests.exceptions.ConnectionError()
    )
    def test_requestStatus_handles_connection_error(self, mock_get):
        self.assertEqual({}, self.homeserver.requestStatus())

    @mock.patch(
        "requests.get",
        side_effect=json.JSONDecodeError("invalid", doc="", pos=0),
    )
    def test_requestStatus_handles_invalid_json(self, mock_get):
        self.assertEqual({}, self.homeserver.requestStatus())

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestSetup(self, mock_get):
        expected = ClageHomeServerMapper().mapApiSetupResponse(
            SAMPLE_API_SETUP_RESPONSE
        )
        self.assertEqual(expected, self.homeserver.requestSetup())

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestSetup_unavailable(self, mock_get):
        homeserver = ClageHomeServer(
            "192.168.0.78", "F8F005DB0CD7", "UNKNOWN_ID", ""
        )
        self.assertEqual({}, homeserver.requestSetup())

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestStatusRaw(self, mock_get):
        self.assertEqual(
            SAMPLE_API_STATUS_RESPONSE, self.homeserver.requestStatusRaw()
        )

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_requestSetupRaw(self, mock_get):
        self.assertEqual(
            SAMPLE_API_SETUP_RESPONSE, self.homeserver.requestSetupRaw()
        )

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_GetConsumptionTotals(self, mock_get):
        totals = self.homeserver.GetConsumptionTotals()
        self.assertEqual(totals["number_of_watertaps"], 2)
        self.assertEqual(totals["usage_time"], 3.0)
        self.assertEqual(totals["consumption_energy"], 4.5)
        self.assertEqual(totals["consumption_water"], 7.5)

    @mock.patch("requests.get", side_effect=mocked_request_get)
    def test_GetConsumptionFromLog(self, mock_get):
        totals = self.homeserver.GetConsumptionFromLog()
        self.assertEqual(totals["number_of_watertaps"], 2)
        self.assertEqual(totals["usage_time"], 3.0)
        self.assertEqual(totals["consumption_energy"], 4.5)
        self.assertEqual(totals["consumption_water"], 7.5)

    @mock.patch(
        "requests.get", side_effect=requests.exceptions.ConnectionError()
    )
    def test_consumption_handles_connection_error(self, mock_get):
        self.assertEqual({}, self.homeserver.GetConsumptionTotals())
        self.assertEqual({}, self.homeserver.GetConsumptionFromLog())

    @mock.patch("requests.put", side_effect=mocked_request_put)
    def test_setTemperature(self, mock_put):
        response = self.homeserver.setTemperature(45.0)
        mock_put.assert_called_once_with(
            url=SETPOINT_URL,
            auth=("appuser", "smart"),
            data={"data": "450", "cid": "1"},
            timeout=5,
            verify=False,
        )
        self.assertEqual(response["heater_status_setpoint"], 60.0)

    @mock.patch(
        "requests.put", side_effect=requests.exceptions.ConnectionError()
    )
    def test_setTemperature_handles_connection_error(self, mock_put):
        self.assertEqual({}, self.homeserver.setTemperature(45.0))

    @mock.patch("requests.put", side_effect=mocked_request_put)
    def test_setFlowMax_modes_and_values(self, mock_put):
        expected = {
            "AUTO": "254",
            "ECO": "253",
            "Aus": "255",
            "off": "255",
            6.5: "65",
            "6,5": "65",
            25: "250",
            0: "0",
        }
        for value, api_value in expected.items():
            with self.subTest(value=value):
                mock_put.reset_mock()
                self.homeserver.setFlowMax(value)
                mock_put.assert_called_once_with(
                    url=SETUP_URL,
                    auth=("appuser", "smart"),
                    data={"flowMax": api_value},
                    timeout=5,
                    verify=False,
                )

    def test_setFlowMax_rejects_invalid_values(self):
        for value in ("invalid", 26, -1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.homeserver.setFlowMax(value)

    @mock.patch("requests.put", side_effect=mocked_request_put)
    def test_setScaldProtection(self, mock_put):
        expected = {55: "550", 0: "0", 42.5: "425"}
        for value, api_value in expected.items():
            with self.subTest(value=value):
                mock_put.reset_mock()
                self.homeserver.setScaldProtection(value)
                mock_put.assert_called_once_with(
                    url=SETUP_URL,
                    auth=("appuser", "smart"),
                    data={"scaldProtection": api_value},
                    timeout=5,
                    verify=False,
                )

    def test_setScaldProtection_rejects_invalid_values(self):
        for value in (-1, 61):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.homeserver.setScaldProtection(value)

    @mock.patch("requests.put", side_effect=mocked_request_put)
    def test_setLoadShedding_and_sound(self, mock_put):
        self.homeserver.setLoadShedding(True)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appuser", "smart"),
            data={"loadShedding": "1"},
            timeout=5,
            verify=False,
        )
        mock_put.reset_mock()
        self.homeserver.setLoadShedding(False)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appuser", "smart"),
            data={"loadShedding": "0"},
            timeout=5,
            verify=False,
        )
        mock_put.reset_mock()
        self.homeserver.setSound(True)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appuser", "smart"),
            data={"sound": "1"},
            timeout=5,
            verify=False,
        )
        mock_put.reset_mock()
        self.homeserver.setSound(False)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appuser", "smart"),
            data={"sound": "0"},
            timeout=5,
            verify=False,
        )

    @mock.patch(
        "requests.put", side_effect=requests.exceptions.ConnectionError()
    )
    def test_setup_setters_handle_connection_error(self, mock_put):
        self.assertEqual({}, self.homeserver.setFlowMax("AUTO"))
        self.assertEqual({}, self.homeserver.setScaldProtection(55))
        self.assertEqual({}, self.homeserver.setLoadShedding(True))
        self.assertEqual({}, self.homeserver.setSound(True))

    def test_write_credentials_must_be_specified_together(self):
        with self.assertRaises(ValueError):
            ClageHomeServer(
                "192.168.0.78",
                "F8F005DB0CD7",
                "2049DB0CD7",
                "",
                writeUsername="appadmin",
            )
        with self.assertRaises(ValueError):
            ClageHomeServer(
                "192.168.0.78",
                "F8F005DB0CD7",
                "2049DB0CD7",
                "",
                writePassword="admin",
            )

    @mock.patch("requests.put")
    def test_write_falls_back_to_admin_credentials(self, mock_put):
        mock_put.side_effect = [
            MockResponse(None, status_code=403),
            MockResponse(deepcopy(SAMPLE_API_SETUP_RESPONSE)),
        ]
        homeserver = ClageHomeServer(
            "192.168.0.78",
            "F8F005DB0CD7",
            "2049DB0CD7",
            "",
            writeUsername="appadmin",
            writePassword="adminpass",
        )

        result = homeserver.setSound(False)

        self.assertEqual(result["heater_setup_sound"], 1)
        self.assertEqual(mock_put.call_count, 2)
        self.assertEqual(mock_put.call_args_list[0].kwargs["auth"], ("appuser", "smart"))
        self.assertEqual(
            mock_put.call_args_list[1].kwargs["auth"], ("appadmin", "adminpass")
        )

        mock_put.reset_mock()
        mock_put.side_effect = [
            MockResponse(deepcopy(SAMPLE_API_SETUP_RESPONSE)),
        ]
        homeserver.setSound(True)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appadmin", "adminpass"),
            data={"sound": "1"},
            timeout=5,
            verify=False,
        )

    @mock.patch("requests.put", side_effect=mocked_request_put)
    def test_write_uses_appuser_first_with_admin_credentials(self, mock_put):
        homeserver = ClageHomeServer(
            "192.168.0.78",
            "F8F005DB0CD7",
            "2049DB0CD7",
            "",
            writeUsername="appadmin",
            writePassword="adminpass",
        )
        homeserver.setSound(False)
        mock_put.assert_called_once_with(
            url=SETUP_URL,
            auth=("appuser", "smart"),
            data={"sound": "0"},
            timeout=5,
            verify=False,
        )

    @mock.patch("requests.put")
    def test_write_raises_without_admin_credentials_on_forbidden(self, mock_put):
        mock_put.return_value = MockResponse(None, status_code=403)
        with self.assertRaises(requests.exceptions.HTTPError) as context:
            self.homeserver.setSound(False)
        self.assertEqual(context.exception.response.status_code, 403)
        mock_put.assert_called_once()
