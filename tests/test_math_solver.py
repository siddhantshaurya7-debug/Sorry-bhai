import unittest

from app.math_solver import solve_math_query


class MathSolverTests(unittest.TestCase):
    def test_solve_equation(self):
        result = solve_math_query("solve x**2 - 5*x + 6 = 0")
        self.assertEqual(result.operation, "solve")
        self.assertEqual(result.output, [2, 3])

    def test_differentiate(self):
        result = solve_math_query("differentiate x**3")
        self.assertEqual(str(result.output), "3*x**2")

    def test_integrate(self):
        result = solve_math_query("integrate 2*x")
        self.assertEqual(str(result.output), "x**2 + C")


if __name__ == "__main__":
    unittest.main()
