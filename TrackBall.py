#!/usr/bin/env pybricks-micropython

# SECTION 8: BALL SEARCH AND ALIGNMENT FUNCTIONS
# These handle finding and steering towards orange balls using the Pixy camera.
# =============================================================================
from pybricks.tools import StopWatch
from PixySetup import SIG_ORANGE, find_ball, find_largest_ball, get_ball_error   
from LineFollowing import ALIGNMENT_THRESHOLD, CAMERA_STEER_KP, BALL_APPROACH_SPEED
from BasicMovement import stop_robot
from RobotSettings import ev3, robot

def search_for_ball(signature=SIG_ORANGE, timeout_ms=3000):
    """
    Rotates the robot slowly to search for a ball with the given signature.
    Stops rotating as soon as the camera detects the ball.

    Parameters:
        signature (int): Ball colour to search for (default: orange).
        timeout_ms (int): Maximum time to search before giving up (ms).

    Returns:
        bool: True if ball was found, False if timed out.
    """
    timer = StopWatch()
    timer.reset()

    ev3.screen.print("Searching for ball...")

    # Slowly rotate right while watching camera
    while timer.time() < timeout_ms:
        robot.drive(0, 50)  # Rotate right at 50 deg/s

        block = find_ball(signature)
        if block is not None:
            stop_robot()
            ev3.screen.print("Ball found!")
            return True

    stop_robot()

    # If not found rotating right, try rotating left
    timer.reset()
    while timer.time() < timeout_ms:
        robot.drive(0, -50)  # Rotate left at 50 deg/s

        block = find_ball(signature)
        if block is not None:
            stop_robot()
            ev3.screen.print("Ball found!")
            return True

    stop_robot()
    ev3.screen.print("No ball found.")
    return False


def align_to_ball(signature=SIG_ORANGE, timeout_ms=3000):
    """
    Rotates the robot until the detected ball is centred in the camera frame.
    Uses proportional steering based on the horizontal pixel error.

    Parameters:
        signature (int): Ball colour to align to.
        timeout_ms (int): Maximum time to spend aligning (ms).

    Returns:
        bool: True if aligned successfully, False if timed out.
    """
    timer = StopWatch()
    timer.reset()

    while timer.time() < timeout_ms:
        block = find_largest_ball(signature)

        if block is None:
            # Ball lost during alignment — stop and return failure
            stop_robot()
            return False

        error = get_ball_error(block)

        if abs(error) < ALIGNMENT_THRESHOLD:
            # Ball is centred — alignment done
            stop_robot()
            return True

        # Steer toward ball: positive error = ball right = turn right
        turn_rate = CAMERA_STEER_KP * error
        robot.drive(0, turn_rate)  # Rotate in place to centre ball

    stop_robot()
    return False


def approach_ball(signature=SIG_ORANGE, timeout_ms=5000):
    """
    Drives toward a detected ball while continuously steering to keep it centred.
    Stops when the ball appears large enough (close enough) to trap.

    Parameters:
        signature (int): Ball colour to approach.
        timeout_ms (int): Maximum time for approach (ms).

    Returns:
        bool: True if robot reached ball, False if lost or timed out.
    """
    timer = StopWatch()
    timer.reset()

    # Minimum block area (px²) to consider we've reached the ball
    # Adjust based on your camera height and ball size
    CLOSE_ENOUGH_AREA = 2500  # <-- TUNE: approx area when ball is at trap distance

    ev3.screen.print("Approaching ball...")

    while timer.time() < timeout_ms:
        block = find_largest_ball(signature)

        if block is None:
            # Ball lost — stop and try re-finding
            stop_robot()
            return False

        area = block['w'] * block['h']

        if area >= CLOSE_ENOUGH_AREA:
            # Close enough to trap
            stop_robot()
            return True

        # Calculate horizontal error and steer to correct
        error = get_ball_error(block)
        turn_correction = CAMERA_STEER_KP * error

        # Drive forward while correcting steering
        robot.drive(BALL_APPROACH_SPEED, turn_correction)

    stop_robot()
    return False
