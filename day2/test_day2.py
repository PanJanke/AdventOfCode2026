import unittest

from day2.day2 import steps_calculator


class StepsCalculatorTest(unittest.TestCase):
    def test_same_letter_takes_six_steps(self):
        self.assertEqual(steps_calculator("r", "r"), 6)
        self.assertEqual(steps_calculator("o", "o"), 6)

    def test_moves_forward_around_the_loop(self):
        self.assertEqual(steps_calculator("r", "y"), 2)
        self.assertEqual(steps_calculator("y", "r"), 4)
        self.assertEqual(steps_calculator("b", "r"), 2)


if __name__ == "__main__":
    unittest.main()
