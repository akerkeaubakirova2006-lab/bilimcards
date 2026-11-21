import math
from datetime import datetime, timedelta
from typing import Tuple

class FSRSService:
    """
    Free Spaced Repetition Scheduler (FSRS) implementation.
    Tracks Stability (S), Difficulty (D), and calculates new interval based on target retention (default 90%).
    Ratings:
      1 = Again (forgotten / failed)
      2 = Hard (recalled with significant effort)
      3 = Good (recalled successfully)
      4 = Easy (instant recall)
    """
    def __init__(self, desired_retention: float = 0.9):
        self.desired_retention = desired_retention
        # Default FSRS initial stability weights for ratings [1, 2, 3, 4]
        self.w_init_s = [0.4, 0.9, 2.3, 5.8]

    def schedule_review(
        self,
        rating: int,
        days_elapsed: float = 0.0,
        current_stability: float = 0.0,
        current_difficulty: float = 5.0,
        is_new: bool = False
    ) -> Tuple[float, float, float, int, datetime]:
        """
        Returns:
          (new_stability, new_difficulty, retrievability, interval_days, next_review_date)
        """
        rating = max(1, min(4, rating))

        if is_new or current_stability <= 0.0:
            stability = self.w_init_s[rating - 1]
            difficulty = min(max(5.0 - (rating - 3) * 1.0, 1.0), 10.0)
            retrievability = 1.0
        else:
            # Retrievability forgetting curve: R = (1 + 19/9 * t / S)^(-1)
            factor = 19.0 / 9.0
            retrievability = (1.0 + factor * (days_elapsed / current_stability)) ** -1.0

            # Update difficulty: mean reversion towards center
            delta_d = -0.8 * (rating - 3)
            difficulty = current_difficulty + delta_d * (10.0 - current_difficulty) / 9.0
            difficulty = min(max(difficulty, 1.0), 10.0)

            # Update stability
            if rating == 1:  # Again (Lapse)
                stability = max(0.1, current_stability * 0.2 * (difficulty ** -0.15) * ((1.0 - retrievability) * 2.0))
            else:  # Success (Hard, Good, Easy)
                hard_penalty = 0.8 if rating == 2 else 1.0
                easy_bonus = 1.3 if rating == 4 else 1.0
                stability = current_stability * (
                    1.0 + 11.0 * (difficulty ** -0.8) * (current_stability ** -0.2) * (1.0 - retrievability) * hard_penalty * easy_bonus
                )

        # Calculate next interval based on desired retention rate:
        # R = (1 + 19/9 * t / S)^(-1) -> t = (S / (19/9)) * (R^(-1) - 1)
        factor = 19.0 / 9.0
        calculated_interval = (stability / factor) * ((self.desired_retention ** -1.0) - 1.0)
        interval_days = max(1, round(calculated_interval))

        if rating == 1:
            interval_days = 1

        next_review_date = datetime.utcnow() + timedelta(days=interval_days)

        return (
            round(stability, 4),
            round(difficulty, 2),
            round(retrievability, 4),
            interval_days,
            next_review_date
        )

fsrs_service = FSRSService(desired_retention=0.90)
