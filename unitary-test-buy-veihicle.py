import unittest
from unittest.mock import patch

import requests  # pyright: ignore[reportMissingModuleSource]


class BuyVehicleApiTest(unittest.TestCase):
    API_URL = "http://localhost:5000/api/buy-vehicle"
    #post test
    @patch("requests.post")
    def test_buy_vehicle_success(self, mock_post):
        mock_post.return_value.status_code = 201
        mock_post.return_value.json.return_value = {
            "success": True,
            "message": "Vehicle purchased successfully",
        }

        vehicle = {
            "vehicle_name": "Sedan",
            "brand": "Toyota",
            "model": "Corolla",
            "year": 2024,
            "price": 85000,
        }

        response = requests.post(self.API_URL, json=vehicle, timeout=10)

        mock_post.assert_called_once_with(self.API_URL, json=vehicle, timeout=10)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["success"])
    #get test
    @patch("requests.get")
    def test_get_vehicle_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            "success": True,
            "vehicle": {
                "vehicle_name": "Sedan",
                "brand": "Toyota",
                "model": "Corolla",
                "year": 2024,
                "price": 85000,
            },
        }

        response = requests.get(self.API_URL, timeout=10)

        mock_get.assert_called_once_with(self.API_URL, timeout=10)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
    #update-put test
    @patch("requests.put")
    def test_update_vehicle_success(self, mock_put):
        mock_put.return_value.status_code = 200
        mock_put.return_value.json.return_value = {
            "success": True,
            "message": "Vehicle updated successfully",
        }

        vehicle_id = 1
        updated_vehicle = {
            "vehicle_name": "Sedan",
            "brand": "Honda",
            "model": "Corolla",
            "year": 2025,
            "price": 25000,
        }

        response = requests.put(f"{self.API_URL}/{vehicle_id}", json=updated_vehicle, timeout=10)

        mock_put.assert_called_once_with(f"{self.API_URL}/{vehicle_id}", json=updated_vehicle, timeout=10)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"]) 
    


if __name__ == "__main__":
    unittest.main()
