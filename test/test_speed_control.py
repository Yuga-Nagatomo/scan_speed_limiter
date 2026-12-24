
# SPDX-FileCopyrightText: 2026 Yuga Nagatomo
# SPDX-License-Identifier: BSD-3-Clause

import pytest

from scan_speed_limiter.speed_control import calculate_speed_scale


def test_far_obstacle():
    assert calculate_speed_scale(1.5) == 1.0


def test_middle_obstacle():
    assert calculate_speed_scale(0.65) == pytest.approx(0.5)


def test_close_obstacle():
    assert calculate_speed_scale(0.2) == 0.0


def test_no_distance():
    assert calculate_speed_scale(None) == 0.0


def test_invalid_distance():
    assert calculate_speed_scale(float('nan')) == 0.0


def test_invalid_thresholds():
    with pytest.raises(ValueError):
        calculate_speed_scale(0.5, 0.3, 0.3)
