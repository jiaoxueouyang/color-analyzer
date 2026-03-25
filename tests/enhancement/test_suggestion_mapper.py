import pytest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.enhancement.suggestion_mapper import (
    SuggestionMapper, Action, ActionType
)


@pytest.fixture
def mapper():
    return SuggestionMapper()


@pytest.fixture
def sample_advice():
    class MockAdvice:
        issue = 'highlight_low'
        dimension = '高光'
        score = 50
        detail = {}
    return [MockAdvice()]


def test_map_basic(mapper, sample_advice):
    actions = mapper.map(sample_advice, intensity=0.8)
    assert len(actions) > 0
    assert actions[0].action_type == ActionType.HIGHLIGHT_BOOST


def test_map_dynamic_range(mapper):
    class MockAdvice:
        issue = 'dynamic_range_low'
    actions = mapper.map([MockAdvice()])
    assert len(actions) > 0


def test_map_local_contrast(mapper):
    class MockAdvice:
        issue = 'local_contrast_low'
    actions = mapper.map([MockAdvice()])
    assert actions[0].action_type == ActionType.CLAHE


def test_map_saturation_low(mapper):
    class MockAdvice:
        issue = 'saturation_low'
    actions = mapper.map([MockAdvice()])
    assert actions[0].action_type == ActionType.SATURATION


def test_map_shadow(mapper):
    class MockAdvice:
        issue = 'shadow_low'
    actions = mapper.map([MockAdvice()])
    assert actions[0].action_type == ActionType.SHADOW_BOOST


def test_map_midtone(mapper):
    class MockAdvice:
        issue = 'midtone_concentrated'
    actions = mapper.map([MockAdvice()])
    assert actions[0].action_type == ActionType.S_CURVE


def test_execute_action(mapper):
    image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    action = Action(
        action_type=ActionType.SATURATION,
        params={'delta': 20},
        description="test"
    )
    result = mapper.execute_action(image, action)
    assert result.shape == image.shape


def test_execute_clahe_action(mapper):
    image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    action = Action(
        action_type=ActionType.CLAHE,
        params={'clip_limit': 2.0, 'grid_size': (8, 8)},
        description="test clahe"
    )
    result = mapper.execute_action(image, action)
    assert result.shape == image.shape


def test_execute_s_curve_action(mapper):
    image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    action = Action(
        action_type=ActionType.S_CURVE,
        params={'strength': 0.5},
        description="test s curve"
    )
    result = mapper.execute_action(image, action)
    assert result.shape == image.shape


def test_empty_advice_list(mapper):
    actions = mapper.map([], intensity=1.0)
    assert len(actions) == 0


def test_unknown_issue(mapper):
    class MockAdvice:
        issue = 'unknown_issue'
    actions = mapper.map([MockAdvice()])
    assert len(actions) == 0


def test_action_intensity_scaling(mapper):
    class MockAdvice:
        issue = 'saturation_low'
    
    actions_low = mapper.map([MockAdvice()], intensity=0.5)
    actions_high = mapper.map([MockAdvice()], intensity=1.0)
    
    assert actions_low[0].params['delta'] < actions_high[0].params['delta']
