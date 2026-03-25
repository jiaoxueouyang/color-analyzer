DEFAULT_COLOR_COUNT = 6
MIN_COLOR_COUNT = 1
MAX_COLOR_COUNT = 10
LAB_SIMILARITY_THRESHOLD = 5.0
BACKGROUND_RATIO_THRESHOLD = 70.0

MIN_ADJUSTMENT = -100
MAX_ADJUSTMENT = 100

WCAG_AA_RATIO = 4.5
WCAG_AAA_RATIO = 7.0

HISTORY_LIMIT = 100
RANDOM_STATE = 42

HARMONY_SATURATION_PENALTY = True
HARMONY_VALUE_PENALTY = True
HARMONY_IDEAL_DIFFS = [0, 60, 120, 180]
HARMONY_GAUSSIAN_SIGMA = 15.0

HDR_HIGHLIGHT_THRESHOLD = 200
HDR_SHADOW_THRESHOLD = 55
HDR_HIGHLIGHT_LOW_RATIO = 8.0
HDR_HIGHLIGHT_HIGH_RATIO = 20.0
HDR_SHADOW_LOW_RATIO = 5.0
HDR_SHADOW_HIGH_RATIO = 25.0
HDR_MIDTONE_HIGH_RATIO = 70.0
HDR_DYNAMIC_RANGE_LOW = 180

ENHANCEMENT_DEFAULTS = {
    'default_intensity': 0.7,
    'preview_scale': 0.5,
    'default_style': 'balanced',
    'anime_clip_limit': 1.5,
    'anime_grid_size': (16, 16),
    'hdr_clip_limit': 2.5,
    'max_history_steps': 20,
}

STYLE_PRESETS = {
    'anime': {
        'saturation_delta': 15,
        'clip_limit': 1.5,
        'sharpness': 0.3,
        'grid_size': (16, 16),
    },
    'hdr': {
        'dynamic_range_stretch': True,
        'highlight_boost': 20,
        'shadow_boost': 15,
        'local_contrast': True,
    },
    'vivid': {
        'saturation_delta': 30,
        'contrast_boost': 1.2,
    },
    'soft': {
        'brightness_boost': 10,
        'contrast_reduce': 0.9,
    },
}
