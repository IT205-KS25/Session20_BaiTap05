import unittest
from BT05 import calc_actual_withdrawal

# UNIT TEST — Hàm calc_actual_withdrawal()
class TestCalcActualWithdrawal(unittest.TestCase):

    # Test case 1: Rút 100 token → nhận về 90.0 (trừ 10% phí)
    def test_normal_withdrawal(self):
        self.assertEqual(calc_actual_withdrawal(100), 90.0)

    # Test case 2: Số âm → sinh ra ValueError
    def test_negative_amount_raises_error(self):
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(-50)

    # Test case 3: Bằng 0 → sinh ra ValueError
    def test_zero_amount_raises_error(self):
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(0)

    # Test case 4: Rút 500 token → nhận về 450.0
    def test_large_withdrawal(self):
        self.assertEqual(calc_actual_withdrawal(500), 450.0)

    # Test case 5: Rút số thập phân → tính đúng 90%
    def test_decimal_withdrawal(self):
        self.assertAlmostEqual(calc_actual_withdrawal(333.3), 333.3 * 0.9)


if __name__ == "__main__":
    unittest.main()