
# SPDX-FileCopyrightText: 2026 Yuga Nagatomo
# SPDX-License-Identifier: BSD-3-Clause

import math


def calculate_speed_scale(
    nearest_distance,
    slow_down_distance=1.0,
    stop_distance=0.3,
):
    """Calculate the forward speed scale from obstacle distance."""
    if slow_down_distance <= stop_distance:
        raise ValueError('slow_down_distance must be greater than stop_distance')

    if nearest_distance is None or not math.isfinite(nearest_distance):
        return 0.0

    if nearest_distance <= stop_distance:
        return 0.0

    if nearest_distance >= slow_down_distance:
        return 1.0

    return (
        (nearest_distance - stop_distance)
        / (slow_down_distance - stop_distance)
    )
