import pytest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.enhancement.auto_enhancer import AutoEnhancer, EnhancementPlan


@pytest.fixture
def enhancer():
    return AutoEnhancer()


@pytest.fixture
def sample_image():
    return np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)


@pytest.fixture
def sample_report():
    return {
        'metrics': {
            'dynamic_range': 150,
            'highlight_ratio': 8,
            'shadow_ratio': 30,
            'local_contrast_improvement': 3
        },
        'advice': [],
        'hdr_suggestions': [
            {'issue': 'highlight_low', 'action': 'curves', 'params': {'highlight_boost': 20}}
        ]
    }


def test_generate_plan(enhancer, sample_report):
    plan = enhancer.generate_plan(sample_report, intensity=0.8, style='balanced')
    assert isinstance(plan, EnhancementPlan)


def test_generate_anime_plan(enhancer, sample_report):
    plan = enhancer.generate_plan(sample_report, intensity=1.0, style='anime')
    assert isinstance(plan, EnhancementPlan)
    assert len(plan.operations) > 0


def test_generate_hdr_plan(enhancer, sample_report):
    plan = enhancer.generate_plan(sample_report, intensity=1.0, style='hdr')
    assert isinstance(plan, EnhancementPlan)


def test_enhance_from_report(enhancer, sample_image, sample_report):
    result = enhancer.enhance_from_report(sample_image, sample_report, intensity=0.8)
    assert result.shape == sample_image.shape
    assert result.dtype == np.uint8


def test_enhance_with_plan(enhancer, sample_image):
    plan = EnhancementPlan(operations=[], total_intensity=1.0)
    result = enhancer.enhance(sample_image, plan)
    assert result.shape == sample_image.shape


def test_anime_style_operations(enhancer):
    report = {'metrics': {}, 'advice': []}
    plan = enhancer.generate_plan(report, intensity=1.0, style='anime')
    descriptions = [op.description for op in plan.operations]
    assert any('CLAHE' in d for d in descriptions)
    assert any('饱和度' in d for d in descriptions)


def test_hdr_style_operations(enhancer):
    report = {
        'metrics': {
            'dynamic_range': 150,
            'highlight_ratio': 5,
            'shadow_ratio': 40,
            'local_contrast_improvement': 3
        }
    }
    plan = enhancer.generate_plan(report, intensity=1.0, style='hdr')
    assert len(plan.operations) > 0


def test_balanced_plan_with_advice(enhancer):
    class MockAdvice:
        issue = 'saturation_low'
    
    report = {
        'advice': [MockAdvice()],
        'hdr_suggestions': []
    }
    plan = enhancer.generate_plan(report, intensity=1.0, style='balanced')
    assert len(plan.operations) > 0


def test_empty_report(enhancer):
    report = {}
    plan = enhancer.generate_plan(report, intensity=0.5)
    assert isinstance(plan, EnhancementPlan)


def test_preserve_image_dtype(enhancer, sample_image):
    result = enhancer.enhance_from_report(sample_image, {}, intensity=0.5)
    assert result.dtype == np.uint8
