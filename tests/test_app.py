import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


class NutriCareTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app({"TESTING": True, "DATABASE": self.db_path})
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_all_primary_routes_render_ok(self):
        routes = [
            "/",
            "/children/",
            "/growth/",
            "/nutrition/",
            "/meals/",
            "/inventory/",
            "/reports/",
            "/settings/",
        ]
        for path in routes:
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200, f"Route {path} returned {resp.status_code}")

    def test_child_crud_and_validation(self):
        # Validation failure preserves entered input
        resp = self.client.post(
            "/children/",
            data={
                "action": "create",
                "full_name": "Test Baby",
                "dob": "2099-01-01",
                "sex": "Female",
                "caregiver_name": "Test Parent",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Date of birth cannot be in the future", resp.data)
        self.assertIn(b"Test Baby", resp.data)

        # Successful creation
        resp = self.client.post(
            "/children/",
            data={
                "action": "create",
                "full_name": "Tara Demo",
                "dob": "2024-06-15",
                "sex": "Female",
                "caregiver_name": "Sita Demo",
                "caregiver_relation": "Mother",
                "contact_phone": "",
                "notes": "Demo child",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Tara Demo", resp.data)
        self.assertIn(b"Registered Tara Demo successfully", resp.data)

        # Search finds the newly created child
        resp = self.client.get("/children/?q=Tara")
        self.assertIn(b"Tara Demo", resp.data)

    def test_growth_crud_and_csv_export(self):
        # Create growth record for child 1
        resp = self.client.post(
            "/growth/",
            data={
                "action": "create",
                "child_id": "1",
                "recorded_date": "2026-11-20",
                "weight_kg": "8.95",
                "height_cm": "73.2",
                "notes": "Test check-in",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"8.95 kg", resp.data)
        self.assertIn(b"73.2 cm", resp.data)

        # Invalid weight rejected
        resp = self.client.post(
            "/growth/",
            data={
                "action": "create",
                "child_id": "1",
                "recorded_date": "2026-11-21",
                "weight_kg": "99",
                "height_cm": "74",
            },
        )
        self.assertIn(b"Weight must be between 0.5 kg and 50 kg", resp.data)

        # CSV export
        csv_resp = self.client.get("/growth/export.csv?child_id=1")
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn("text/csv", csv_resp.content_type)
        self.assertIn(b"8.95", csv_resp.data)

    def test_inventory_crud_and_stock_adjust(self):
        # Add item
        resp = self.client.post(
            "/inventory/",
            data={
                "action": "create",
                "item_name": "Roasted Chana",
                "category": "Pulses",
                "quantity": "5.0",
                "unit": "kg",
                "min_stock": "4.0",
                "notes": "Snack supply",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Roasted Chana", resp.data)

        # Find created item id via backup JSON
        backup = json.loads(self.client.get("/settings/backup.json").data)
        chana = next(i for i in backup["inventory_items"] if i["item_name"] == "Roasted Chana")

        # Deduct usage dropping below min_stock -> triggers Low Stock
        resp = self.client.post(
            f"/inventory/{chana['id']}/adjust",
            data={"mode": "usage", "amount": "2.0", "note": "Afternoon snack"},
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"3.0 kg", resp.data)

        # Attempting to deduct more than available fails cleanly
        resp = self.client.post(
            f"/inventory/{chana['id']}/adjust",
            data={"mode": "usage", "amount": "99.0", "note": "Too much"},
            follow_redirects=True,
        )
        self.assertIn(b"Cannot deduct 99.0 kg", resp.data)

        # Delete item
        resp = self.client.post(f"/inventory/{chana['id']}/delete", follow_redirects=True)
        self.assertIn(b"Deleted Roasted Chana", resp.data)

    def test_nutrition_and_meals_coverage(self):
        nut_resp = self.client.get("/nutrition/")
        for topic in [b"Iron", b"Calcium", b"Protein", b"Vitamin A", b"Vitamin C", b"Zinc", b"Balanced Meals", b"Responsive Feeding", b"Food Hygiene", b"Safe Food Preparation"]:
            self.assertIn(topic, nut_resp.data)

        meals_resp = self.client.get("/meals/")
        self.assertIn(b"does <strong>not</strong> provide complementary meal recipes for infants under 6 months", meals_resp.data)
        for age in ["6–8 months", "9–11 months", "1–3 years", "3–6 years"]:
            r = self.client.get(f"/meals/?age_group={age}")
            self.assertEqual(r.status_code, 200)

    def test_reports_exports_and_settings_backup_restore(self):
        for ep in [
            "/reports/export/children.csv",
            "/reports/export/growth.csv",
            "/reports/export/inventory.csv",
            "/reports/export/low-stock.csv",
            "/reports/export/summary.csv",
        ]:
            r = self.client.get(ep)
            self.assertEqual(r.status_code, 200)
            self.assertIn("text/csv", r.content_type)

        # Update centre name in settings
        r = self.client.post(
            "/settings/",
            data={
                "centre_name": "Lotus Meadow Anganwadi",
                "centre_code": "AWC-TEST-99",
                "default_unit": "kg",
                "date_format": "YYYY-MM-DD",
                "language_preference": "English (Active)",
                "records_per_page": "8",
                "low_stock_banner": "on",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Lotus Meadow Anganwadi", r.data)

        # Backup and restore
        backup_bytes = self.client.get("/settings/backup.json").data
        r = self.client.post(
            "/settings/restore",
            data={"backup_file": (io.BytesIO(backup_bytes), "backup.json")},
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Restored", r.data)


if __name__ == "__main__":
    unittest.main()
