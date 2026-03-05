#!/usr/bin/env pybricks-micropython

from RobotSettings import robot
from PortsInit import left_light, right_light
from pybricks.tools import StopWatch
from BasicMovement import stop_robot

# Tune these values to match your robot's actual performance on the field.


# --- LINE FOLLOWING ---
# Reflection value that represents the edge of a black line.
# 0 = fully black, 100 = fully white. Target ~50 (the edge of the line).
LINE_THRESHOLD = 45       # <-- ADJUST based on your mat + lighting conditions

# Speed used during line following
LINE_FOLLOW_SPEED = 150   # mm/s  (slower = more accurate)

# Proportional gain for line following correction
# Higher = sharper corrections; lower = smoother but may drift
LINE_KP = 1.2             # <-- TUNE: start at 1.0 and increase if drifting

# --- BALL APPROACH ---
# When the Pixy camera sees a ball, the robot steers toward it.
# This gain controls how aggressively it steers.
CAMERA_STEER_KP = 0.4     # <-- TUNE: start at 0.3 and increase if needed

# Speed used when approaching a detected ball
BALL_APPROACH_SPEED = 150 # mm/s

# X-pixel threshold: if ball X is within this of centre, it's "aligned"
ALIGNMENT_THRESHOLD = 25  # pixels

# --- KICK MECHANISM ---
# Angle (degrees) the holder motor closes to trap the ball
HOLDER_CLOSE_ANGLE = 90    # <-- ADJUST to your trap arm geometry

# Angle (degrees) the kicker motor swings to shoot the ball
KICKER_SWING_ANGLE = 150   # <-- ADJUST to your kicker arm geometry

# Speed for the kicker swing (higher = more powerful kick)
KICKER_SPEED = 600         # deg/s

# Speed for the holder motor
HOLDER_SPEED = 300         # deg/s

# --- GYRO TURNS ---
# Small correction added to gyro turn to account for overshoot
GYRO_TURN_CORRECTION = 2   # degrees  <-- TUNE if turns are over/under-shooting

# --- TIMING ---
# Time to wait (ms) after stopping before reading gyro (lets gyro settle)
GYRO_SETTLE_TIME = 200     # milliseconds

# How long to drive forward when no ball is detected (search sweep)
SEARCH_DRIVE_TIME = 500    # milliseconds

# Distance from barrier to stop and kick (mm from start of approach)
BARRIER_APPROACH_DISTANCE = 150  # <-- ADJUST based on your field setup





# =============================================================================
# SECTION 5: LINE FOLLOWING FUNCTIONS
# The two light sensors (S1 left, S3 right) are used to follow the black lines
# on the field grid. Since they are wide apart, each sensor follows its own
# nearest line independently. This allows the robot to navigate the grid.
# =============================================================================

def follow_line_left(duration_ms):
    """
    Left sensor follows a black line on the left side of the robot.
    Uses proportional control to steer onto the edge of the black line.

    The robot steers so the left sensor reads the LINE_THRESHOLD value,
    which represents the transition between black and white — the line edge.

    Parameters:
        duration_ms (int): How long to follow the line in milliseconds.
    """
    timer = StopWatch()
    timer.reset()

    while timer.time() < duration_ms:
        # Read reflected light from left sensor (0=black, 100=white)
        left_reflection = left_light.reflection()

        # Calculate error: how far we are from the target threshold
        # Positive error = too much white (drifting left off line)
        # Negative error = too much black (drifting right onto line)
        error = left_reflection - LINE_THRESHOLD

        # Proportional correction: larger error = larger steering correction
        correction = LINE_KP * error

        # Apply to drive: speed +/- correction for left/right steering
        # Positive correction steers right, negative steers left
        robot.drive(LINE_FOLLOW_SPEED, correction)

    stop_robot()


def follow_line_right(duration_ms):
    """
    Right sensor follows a black line on the right side of the robot.
    Mirror of follow_line_left but uses the right sensor.

    Parameters:
        duration_ms (int): How long to follow the line in milliseconds.
    """
    timer = StopWatch()
    timer.reset()

    while timer.time() < duration_ms:
        # Read reflected light from right sensor
        right_reflection = right_light.reflection()

        # Error relative to threshold (same logic as left sensor)
        error = right_reflection - LINE_THRESHOLD

        # For right sensor, correction is inverted:
        # if right sensor sees too much white, steer left (negative correction)
        correction = -(LINE_KP * error)

        robot.drive(LINE_FOLLOW_SPEED, correction)

    stop_robot()


def follow_line_dual(duration_ms):
    """
    Uses BOTH sensors together for balanced line following.
    This works best when the robot is straddling a single thick black line
    (the 60mm thick black lines on the WRO field).

    The robot tries to keep both sensors at equal reflection values.
    If left sees more black than right, steer right, and vice versa.

    Parameters:
        duration_ms (int): Duration to follow in milliseconds.
    """
    timer = StopWatch()
    timer.reset()

    while timer.time() < duration_ms:
        left_val = left_light.reflection()
        right_val = right_light.reflection()

        # Difference between sensors = direction error
        # If left is darker (more black), robot has drifted right -> steer left
        # If right is darker (more black), robot has drifted left -> steer right
        error = left_val - right_val

        correction = LINE_KP * error

        robot.drive(LINE_FOLLOW_SPEED, correction)

    stop_robot()