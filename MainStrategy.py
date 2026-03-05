#!/usr/bin/env pybricks-micropython 

""" 
MAIN STRATEGY — ATTACK SEQUENCE
This is the top-level match strategy for the flat (no ramp) side.

STRATEGY OVERVIEW:
The field is divided into a 4x2 grid (4 columns, 2 rows of ball positions).
We start in the start zone near the barrier side corner.

PASS 1: Systematic sweep
  - Start at one corner, follow the first row across the field
  - Use camera to detect and collect each orange ball along the row
  - Kick each ball over barrier as it's collected
  - Move to next row and repeat

PASS 2: Cleanup sweep
  - Return to start, do a second pass to catch any remaining balls
  - Rotate and scan if no balls immediately visible

KEY RULES RESPECTED:
  - Never handle more than 4 balls simultaneously (rule 6.30)
  - Never touch opponent's half (rule 6.29)
  - Always stop within own half
  - Purple ball is avoided at all times 
"""

from PixySetup import SIG_ORANGE, find_ball
from RobotSettings import ev3
from LineFollowing import turn_gyro, reset_gyro
from pybricks.tools import wait
from BasicMovement import move_straight, open_holder, stop_robot
from PurpleballAvoidance import avoid_purple_ball
from TrackBall import search_for_ball, align_to_ball, approach_ball
from HittingBall import trap_and_kick
from BoardNavigation import navigate_to_start_zone


def run_attack_sequence():
    """ 
    Main match strategy: systematically find and kick all orange balls.

    The robot sweeps across each row of the field grid, using the Pixy camera
    to detect orange balls, approach them, trap and kick them over the barrier.

    After each kick, the robot navigates to the next ball position.
    Purple balls are detected and avoided.
    """
    ev3.screen.clear()
    ev3.screen.print("WRO 2026 Start!")
    wait(500)

    # ----- PRE-MATCH: Reset sensors -----
    reset_gyro()           # Zero the gyro heading
    open_holder()          # Make sure holder is open ready to receive balls
    wait(500)

    # ----- ROW 1: Near the barrier -----
    # The first row of balls is closest to the barrier.
    # We drive along it from our starting corner.
    ev3.screen.print("Row 1 sweep...")

    # The robot starts facing forward (toward barrier = 0 degrees heading)
    # Drive to the first ball position row
    move_straight(200)  # Move into the field from start zone
    wait(200)

    # Sweep across row 1 (left to right)
    # The field is ~1181mm per half, with 4 ball columns
    for col in range(4):
        # Check for purple ball before each ball search
        avoid_purple_ball()

        # Search for nearest orange ball
        found = search_for_ball(SIG_ORANGE, timeout_ms=2000)

        if found:
            # Align to ball
            aligned = align_to_ball(SIG_ORANGE, timeout_ms=2000)

            if aligned:
                # Approach ball
                reached = approach_ball(SIG_ORANGE, timeout_ms=4000)

                if reached:
                    # Trap and kick
                    # Before kicking, turn to face barrier (0 degrees heading)
                    turn_gyro(0)
                    trap_and_kick()

        # After kick (or if no ball found), move to next column position
        # Move laterally (~280mm = approx column spacing on this half)
        # <-- ADJUST column spacing based on your field measurements
        if col < 3:
            turn_gyro(90)       # Face right
            move_straight(280)  # Move one column right
            turn_gyro(0)        # Face barrier again
            wait(200)

    # ----- ROW 2: Far from barrier (second row of balls) -----
    ev3.screen.print("Row 2 sweep...")

    # Return to left side of field
    turn_gyro(-90)        # Face left
    move_straight(840)    # Drive back across (~3 column spacings)
    turn_gyro(0)          # Face barrier

    # Move to second row (further from barrier)
    move_straight(220)    # <-- ADJUST: spacing between rows
    wait(200)

    # Sweep across row 2 (same pattern)
    for col in range(4):
        avoid_purple_ball()

        found = search_for_ball(SIG_ORANGE, timeout_ms=2000)

        if found:
            aligned = align_to_ball(SIG_ORANGE, timeout_ms=2000)

            if aligned:
                reached = approach_ball(SIG_ORANGE, timeout_ms=4000)

                if reached:
                    turn_gyro(0)
                    trap_and_kick()

        if col < 3:
            turn_gyro(90)
            move_straight(280)
            turn_gyro(0)
            wait(200)

    # ----- CLEANUP PASS: Random scan for any remaining balls -----
    ev3.screen.print("Cleanup pass...")

    # Return to starting area for a cleanup scan
    navigate_to_start_zone()
    reset_gyro()

    # Do a full 360 scan from centre of field
    for sweep_angle in [0, 45, 90, 135, 180, 225, 270, 315]:
        turn_gyro(sweep_angle)
        wait(300)

        avoid_purple_ball()
        block = find_ball(SIG_ORANGE)

        if block is not None:
            aligned = align_to_ball(SIG_ORANGE, timeout_ms=2000)
            if aligned:
                reached = approach_ball(SIG_ORANGE, timeout_ms=4000)
                if reached:
                    turn_gyro(0)  # Face barrier before kick
                    trap_and_kick()

    # ----- MATCH END: Park safely in own half -----
    turn_gyro(180)       # Face away from barrier
    move_straight(150)   # Back off from barrier slightly
    stop_robot()
    ev3.screen.print("Done! Waiting...")