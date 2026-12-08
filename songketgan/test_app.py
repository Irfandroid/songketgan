import os
import tempfile
import unittest
from app import generate_images

class TestApp(unittest.TestCase):
    def setUp(self):
        self.seed1 = 42
        self.seed2 = 1337
        self.seeds = [self.seed1, self.seed2]
        self.truncation_psi = 0.5
        self.outdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.outdir.cleanup()

    def test_generate_images(self):
        generated_images = generate_images(self.seeds, self.truncation_psi, self.outdir.name)
        self.assertEqual(len(generated_images), 2)
        self.assertTrue(os.path.exists(os.path.join(self.outdir.name, f"image_seed_{self.seed1}.png")))
        self.assertTrue(os.path.exists(os.path.join(self.outdir.name, f"image_seed_{self.seed2}.png")))

if __name__ == "__main__":
    unittest.main()