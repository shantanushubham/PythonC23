from django.test import SimpleTestCase

def add(a, b):
    return a + b


def divide(a, b):
    return a / b


class MyTestClass(SimpleTestCase):

    def test_add_positive_numbers(self):
        expected_vlaue = 3
        actual_value = add(1, 2)
        self.assertEqual(expected_vlaue, actual_value)  # Passed

    def test_divide(self):
        expected_value = 1
        actual_value = divide(4, 2)
        self.assertEqual(expected_value, actual_value)  # Passed

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):  # check if the exception is raised
            divide(1, 0)  # Passed
