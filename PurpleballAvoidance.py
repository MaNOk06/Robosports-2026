#!/usr/bin/env pybricks-micropython


# BALL AVOIDANCE / PURPLE BALL HANDLING
# The purple ball MUST stay on our side (we don't want to kick it over).
# If we detect a purple ball, we steer away from it.
from PixySetup import find_ball, SIG_PURPLE, get_ball_error
from LineFollowing import turn_gyro, gyro
from BasicMovement import move_backward, stop_robot
from RobotSettings import ev3, robot
from pybricks.tools import wait

def avoid_purple_ball():
    """
    If a purple ball is detected in front of the robot, steer away from it.
    This is called during approach to ensure we only target orange balls.

    Strategy:
    - Check for purple ball detection
    - If detected and close/centred, back up and turn away
    """
    block = find_ball(SIG_PURPLE)

    if block is None:
        return  # No purple ball — nothing to do

    error = get_ball_error(block)
    area = block['w'] * block['h']

    # Only react if purple ball is close (large area) and somewhat centred
    if area > 1000 and abs(error) < 60:
        ev3.screen.print("Purple! Avoiding...")
        stop_robot()
        move_backward(100)

        # Turn away from purple ball (turn opposite to its position)
        if error > 0:
            turn_gyro(gyro.angle() - 45)  # Turn left (ball is right)
        else:
            turn_gyro(gyro.angle() + 45)  # Turn right (ball is left)

        wait(300)