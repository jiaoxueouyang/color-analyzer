import pytest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.enhancement.enhancement_engine import EnhancementEngine


@pytest.fixture
def engine():
    return EnhancementEngine()


@pytest.fixture
def sample_image():
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


def test_brightness_contrast(engine, sample_image):
    result = engine.adjust_brightness_contrast(sample_image, alpha=1.2, beta=10)
    assert result.shape == sample_image.shape
    assert result.dtype == np.uint8


def test_histogram_stretch(engine, sample_image):
    result = engine.histogram_stretch(sample_image)
    assert result.shape == sample_image.shape


def test_clahe(engine, sample_image):
    result = engine.apply_clahe(sample_image)
    assert result.shape == sample_image.shape


def test_s_curve(engine, sample_image):
    result = engine.apply_s_curve(sample_image, strength=0.5)
    assert result.shape == sample_image.shape


def test_saturation(engine, sample_image):
    result = engine.adjust_saturation(sample_image, delta_sat=20)
    assert result.shape == sample_image.shape


def test_hue_shift(engine, sample_image):
    result = engine.adjust_hue(sample_image, delta_hue=30)
    assert result.shape == sample_image.shape


def test_unsharp_mask(engine, sample_image):
    result = engine.unsharp_mask(sample_image, sigma=1.0, strength=0.5)
    assert result.shape == sample_image.shape


def test_preset_vivid(engine, sample_image):
    result = engine.apply_preset(sample_image, 'vivid', intensity=0.8)
    assert result.shape == sample_image.shape


def test_preset_anime(engine, sample_image):
    result = engine.apply_preset(sample_image, 'anime', intensity=1.0)
    assert result.shape == sample_image.shape


def test_highlight_boost(engine, sample_image):
    result = engine.highlight_boost(sample_image, amount=20)
    assert result.shape == sample_image.shape


def test_shadow_boost(engine, sample_image):
    result = engine.shadow_boost(sample_image, amount=15)
    assert result.shape == sample_image.shape


def test_color_balance(engine, sample_image):
    result = engine.adjust_color_balance(sample_image, temperature=10)
    assert result.shape == sample_image.shape


def test_preset_soft(engine, sample_image):
    result = engine.apply_preset(sample_image, 'soft', intensity=1.0)
    assert result.shape == sample_image.shape


def test_preset_high_contrast(engine, sample_image):
    result = engine.apply_preset(sample_image, 'high_contrast', intensity=1.0)
    assert result.shape == sample_image.shape


def test_preset_hdr_like(engine, sample_image):
    result = engine.apply_preset(sample_image, 'hdr_like', intensity=1.0)
    assert result.shape == sample_image.shape


def test_grayscale_image(engine):
    gray_image = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    result = engine.apply_clahe(gray_image)
    assert result.shape == gray_image.shape


def test_histogram_stretch_with_custom_range(engine, sample_image):
    result = engine.histogram_stretch(sample_image, in_min=50, in_max=200, out_min=0, out_max=255)
    assert result.shape == sample_image.shape


def test_s_curve_zero_strength(engine, sample_image):
    result = engine.apply_s_curve(sample_image, strength=0)
    assert result.shape == sample_image.shape
