#!/usr/bin/env python
"""Synthetic PNG artwork checks; no repository media samples required."""
import io
import os
import sys
import tempfile
import unittest
import wave

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import music_tag
from music_tag.file import Artwork

try:
    from PIL import Image
except ImportError:
    Image = None


@unittest.skipIf(Image is None, "Pillow not installed")
class PngArtworkTest(unittest.TestCase):
    @staticmethod
    def png(mode):
        with io.BytesIO() as data:
            image = Image.new(mode, (5, 3))
            if mode == 'LA':
                image.putpixel((1, 1), (144, 37))
            image.save(data, format='PNG')
            return data.getvalue()

    def test_grayscale_alpha_artwork(self):
        raw = self.png('LA')
        artwork = Artwork(raw)
        self.assertEqual(artwork.raw, raw)
        self.assertEqual((artwork.width, artwork.height), (5, 3))
        self.assertEqual(artwork.mime, 'image/png')
        self.assertEqual(artwork.depth, 16)
        self.assertEqual(artwork.image.mode, 'LA')
        self.assertEqual(artwork.image.getpixel((1, 1)), (144, 37))

    def test_grayscale_alpha_wave_tag_roundtrip(self):
        raw = self.png('LA')
        frames = bytes(1600)
        with tempfile.TemporaryDirectory() as temp:
            path = os.path.join(temp, 'silent.wav')
            with wave.open(path, 'wb') as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(8000)
                audio.writeframes(frames)
            tags = music_tag.load_file(path)
            tags['artwork'] = raw
            tags.save()
            restored = music_tag.load_file(path)['artwork'].first
            self.assertEqual(restored.raw, raw)
            self.assertEqual(restored.depth, 16)
            self.assertEqual(restored.image.getpixel((1, 1)), (144, 37))
            with wave.open(path, 'rb') as audio:
                self.assertEqual(audio.readframes(audio.getnframes()), frames)

    def test_existing_png_modes_remain_unchanged(self):
        for mode, depth in [('1', 1), ('L', 8), ('P', 8),
                            ('RGB', 24), ('RGBA', 32)]:
            with self.subTest(mode=mode):
                raw = self.png(mode)
                artwork = Artwork(raw)
                self.assertEqual(artwork.raw, raw)
                self.assertEqual(artwork.depth, depth)
                self.assertEqual(artwork.mime, 'image/png')


if __name__ == '__main__':
    unittest.main()
