#!/usr/bin/env pybricks-micropython 


# BOARD NAVIGATION FUNCTIONS
# The field has a grid of black lines. After kicking, the robot uses
# line following to navigate back to collect the next ball.
# =============================================================================

from LineFollowing import follow_line_right, follow_line_dual, turn_gyro, reset_gyro
from BasicMovement import move_straight, stop_robot
from pybricks.tools import wait


def navigate_to_start_zone():
    """
    Drives back toward the start zone area using right line sensor.
    Used after kicking a ball to return to a good scanning position.
    """
    # Turn 180 degrees to face away from barrier
    turn_gyro(180)
    wait(300)

    # Follow line back toward own starting area
    follow_line_right(2000)

    # Reset heading reference after navigation
    reset_gyro()


def navigate_along_row(direction='right', duration_ms=1500):
    """
    Drives along a horizontal row of the grid using dual line following.
    Used to scan across the field looking for balls on each row.

    Parameters:
        direction (str): 'right' or 'left' — which way to drive along the row.
        duration_ms (int): How long to drive along the row.
    """
    if direction == 'right':
        turn_gyro(90)    # Face right
    else:
        turn_gyro(-90)   # Face left

    wait(300)
    follow_line_dual(duration_ms)
    stop_robot()


def navigate_to_next_row():
    """
    Moves the robot forward by one grid row (from one horizontal line to the next).
    The thick black lines are 60mm, thin lines are 20mm.
    Row spacing is approximately 220mm based on field dimensions.
    """
    # Face toward barrier
    turn_gyro(0)
    wait(200)

    # Drive forward one row distance
    move_straight(220)  # <-- ADJUST: measured row spacing on your actual field
    wait(200)