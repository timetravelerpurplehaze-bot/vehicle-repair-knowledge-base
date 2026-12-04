"""Offline checks for the BMW VIN decoder.

The expected models were returned by NHTSA DecodeVinValues on 2026-11-25 for
these partial VINs (the 9th character and the serial are '*', which the API
documents as an unknown character). Example URL:

https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/WBA8B3G5*********?format=json&modelyear=2016

The year-code cases are the rows in 49 CFR 565.15 Table VII as published in
the 2024 CFR XML on govinfo.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import importlib.util

ROOT = Path(__file__).resolve().parents[2]
DECODER_PATH = ROOT / "scripts" / "decode_bmw_vin.py"
SPEC = importlib.util.spec_from_file_location("decode_bmw_vin", DECODER_PATH)
decode_bmw_vin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(decode_bmw_vin)


# model, body, cylinders, displacement_l, fuel, drive, series_text
API_CASES = [
    ("WBACA53*********", 1995, "318i", "Sedan/Saloon", "4", None, "Gasoline", None, "3-Series"),
    ("WBA8B3G5*********", 2016, "340i", "Sedan/Saloon", "6", "3", "Gasoline", None, "3-series"),
    ("WBAFU9C5*********", 2011, "550i", "Sedan/Saloon", "8", "4.4", "Gasoline", "AWD/All-Wheel Drive", "5-Series"),
    ("WBSNB9C*********", 2010, "M5", "Sedan/Saloon", "10", "5.0", "Gasoline", None, "5-Series"),
    ("WBY33HG0*********", 2027, "i5", "Sedan/Saloon", None, None, "Electric", "AWD/All-Wheel Drive", None),
    ("WBADW3C5*********", 2011, "328i", "Convertible/Cabriolet", "6", "3.0", "Gasoline", None, "3-Series"),
]

# Table VII of 49 CFR 565.15 (2024 edition) lists both ends of the 30-year
# cycle for the digit codes: 2005-2009 and 2035-2039.
CFR_DIGIT_WHEN_POSITION_7_IS_NUMERIC = {"5": 2005, "6": 2006, "7": 2007, "8": 2008, "9": 2009}
CFR_WHEN_POSITION_7_IS_A_LETTER = {
    "5": 2035,
    "6": 2036,
    "7": 2037,
    "8": 2038,
    "9": 2039,
    "A": 2010,
    "B": 2011,
    "C": 2012,
    "D": 2013,
    "E": 2014,
    "F": 2015,
    "G": 2016,
    "H": 2017,
    "J": 2018,
    "K": 2019,
    "L": 2020,
    "M": 2021,
    "N": 2022,
    "P": 2023,
    "R": 2024,
    "S": 2025,
    "T": 2026,
    "V": 2027,
    "W": 2028,
    "X": 2029,
    "Y": 2030,
    "1": 2031,
    "2": 2032,
    "3": 2033,
    "4": 2034,
    "5": 2035,
}


class DecodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decoder = decode_bmw_vin.BmwVinDecoder()

    def test_partial_vins_match_vpic_api(self):
        for vin, year, model, body, cylinders, displacement, fuel, drive, series in API_CASES:
            with self.subTest(vin=vin, year=year):
                got = self.decoder.decode(vin, year)
                self.assertEqual(got["model"], model)
                self.assertEqual(got["body_class"], body)
                self.assertEqual(got["cylinders"], cylinders)
                self.assertEqual(got["displacement_l"], displacement)
                self.assertEqual(got["fuel_primary"], fuel)
                self.assertEqual(got["drive_type"], drive)
                self.assertEqual(got["series_text"], series)

    def test_engine_family_follows_model_and_year(self):
        families = self.decoder.engine_families("328i", 2011)
        codes = {row["short_code"] for row in families}
        self.assertIn("N52, N52N, N52KP", codes)
        self.assertIn("N51", codes)
        self.assertTrue(all(row["chassis"].startswith("E9") for row in families))
        e21 = self.decoder.engine_families("320i", 1978)
        self.assertEqual({(row["chassis"], row["long_code"]) for row in e21}, {("E21", "M10B20")})
        decoded = self.decoder.decode("WBADW3C5*********", 2011)
        self.assertEqual(decoded["model"], "328i")
        self.assertEqual(decoded["type_code"], "DW3C5")
        joined = {row["short_code"] for row in decoded["engine_families"]}
        self.assertIn("N51", joined)

    def test_unknown_wmi_has_no_model(self):
        got = self.decoder.decode("1HGCM82633A004352", 2003)
        self.assertIsNone(got["model"])

    def test_bracket_and_star_patterns(self):
        self.assertTrue(decode_bmw_vin.pattern_matches("CA[56]3", "CA53*|******"))
        self.assertTrue(decode_bmw_vin.pattern_matches("CA[56]3", "CA63"))
        self.assertFalse(decode_bmw_vin.pattern_matches("CA[56]3", "CA73"))
        self.assertTrue(decode_bmw_vin.pattern_matches("*****|*[AF]", "AB123|GA123456"))
        self.assertFalse(decode_bmw_vin.pattern_matches("*****|*[AF]", "AB123|GB123456"))

    def test_year_codes_match_cfr_table_vii(self):
        rows = {}
        path = ROOT / "vin" / "model_year_codes.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            rows[row["code"]] = row
        for code, year in CFR_DIGIT_WHEN_POSITION_7_IS_NUMERIC.items():
            self.assertEqual(rows[code]["year_if_position_7_is_a_digit"], year)
        for code, year in CFR_WHEN_POSITION_7_IS_A_LETTER.items():
            self.assertEqual(rows[code]["year_if_position_7_is_a_letter"], year)
        self.assertNotIn("I", rows)
        self.assertNotIn("O", rows)
        self.assertNotIn("Q", rows)
        self.assertNotIn("U", rows)
        self.assertNotIn("Z", rows)
        self.assertNotIn("0", rows)


if __name__ == "__main__":
    unittest.main()
