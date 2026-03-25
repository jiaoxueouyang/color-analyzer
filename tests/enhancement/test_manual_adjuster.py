import pytest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.enhancement.manual_adjuster import ManualAdjuster, AdjustmentParams


@pytest.fixture
def adjuster():
    return ManualAdjuster()


@pytest.fixture
def sample_image():
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


def test_adjust_brightness(adjuster, sample_image):
    params = AdjustmentParams(brightness=30)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_contrast(adjuster, sample_image):
    params = AdjustmentParams(contrast=1.5)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_saturation(adjuster, sample_image):
    params = AdjustmentParams(saturation=20)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_multiple_params(adjuster, sample_image):
    params = AdjustmentParams(
        brightness=10,
        contrast=1.2,
        saturation=15,
        sharpness=0.5
    )
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_reset(adjuster):
    params = adjuster.reset()
    assert params.brightness == 0
    assert params.contrast == 1.0


def test_preview_mode(adjuster, sample_image):
    params = AdjustmentParams(brightness=20)
    result = adjuster.adjust(sample_image, params, preview=True)
    assert result.shape[0] <= sample_image.shape[0]


def test_get_set_params(adjuster):
    params = AdjustmentParams(brightness=50, contrast=1.5)
    adjuster.set_params(params)
    retrieved = adjuster.get_params()
    assert retrieved.brightness == 50
    assert retrieved.contrast == 1.5


def test_to_dict(adjuster):
    params = AdjustmentParams(brightness=30, saturation=10)
    data = adjuster.to_dict(params)
    assert data['brightness'] == 30
    assert data['saturation'] == 10


def test_from_dict(adjuster):
    data = {'brightness': 40, 'contrast': 1.3, 'saturation': 15}
    params = adjuster.from_dict(data)
    assert params.brightness == 40
    assert params.contrast == 1.3
    assert params.saturation == 15


def test_adjust_hue(adjuster, sample_image):
    params = AdjustmentParams(hue=30)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_highlight(adjuster, sample_image):
    params = AdjustmentParams(highlight=20)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_shadow(adjuster, sample_image):
    params = AdjustmentParams(shadow=15)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_sharpness(adjuster, sample_image):
    params = AdjustmentParams(sharpness=1.0)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_adjust_temperature(adjuster, sample_image):
    params = AdjustmentParams(temperature=10)
    result = adjuster.adjust(sample_image, params)
    assert result.shape == sample_image.shape


def test_apply_to_full_image(adjuster, sample_image):
    params = AdjustmentParams(brightness=20, contrast=1.2)
    result = adjuster.apply_to_full_image(sample_image, params)
    assert result.shape == sample_image.shape
    assert result.dtype == np.uint8
