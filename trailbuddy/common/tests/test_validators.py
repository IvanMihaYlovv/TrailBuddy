from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from trailbuddy.common.validators import FileSizeValidator, OnlyLettersValidator


class FileSizeValidatorTests(TestCase):
    def test_file_size_validator_when_file_is_small__should_do_nothing(self):
        validator = FileSizeValidator(1)
        file = SimpleUploadedFile('small.jpg', b'a' * 1024)

        result = validator(file)

        self.assertIsNone(result)

    def test_file_size_validator_when_file_is_too_big__should_raise(self):
        validator = FileSizeValidator(1)
        file = SimpleUploadedFile('big.jpg', b'a' * (1024 * 1024 + 1))

        with self.assertRaises(ValidationError) as context:
            validator(file)

        self.assertIn('1MB', str(context.exception))


class OnlyLettersValidatorTests(TestCase):
    def test_only_letters_validator_when_letters_and_spaces__should_do_nothing(self):
        result = OnlyLettersValidator()('Ivan Petrov-Ivanov')

        self.assertIsNone(result)

    def test_only_letters_validator_when_has_digit__should_raise(self):
        with self.assertRaises(ValidationError):
            OnlyLettersValidator()('Ivan1')
