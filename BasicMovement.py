#!/usr/bin/env pybricks-micropython

from RobotSettings import robot, ev3
from PortsInit import gyro
from pybricks.tools import wait
from LineFollowing import GYRO_TURN_CORRECTION, GYRO_SETTLE_TIME

# BASICMOVEMENT FUNCTIONS
# These are the core building blocks — all higher-level logic uses these.


def stop_robot():
    """
    Immediately stops all drive motors and holds position.
    Used after every movement segment and in emergency situations.
    """
    robot.stop()


def move_straight(distance_mm, speed=200):
    """
    Drives the robot in a straight line for a specified distance.

    Parameters:
        distance_mm (int/float): Distance to travel in millimetres.
                                 Positive = forward, negative = backward.
        speed (int): Speed in mm/s. Defaults to 200.
    """
    # Update drive speed before moving
    robot.settings(straight_speed=abs(speed))

    # Drive straight for the given distance, then stop and hold
    robot.straight(distance_mm)


def move_backward(distance_mm, speed=150):
    """
    Drives the robot backward for a specified distance.
    This is just move_straight with a negative value for clarity.

    Parameters:
        distance_mm (int/float): Distance in mm to move backward.
        speed (int): Speed in mm/s.
    """
    move_straight(-abs(distance_mm), speed)


def turn_gyro(target_angle_deg):
    """
    Turns the robot to an absolute heading using the gyro sensor.
    This is more accurate than using DriveBase's built-in turn,
    because we directly read the gyro to control the turn.

    Parameters:
        target_angle_deg (int/float): The desired gyro angle in degrees.
                                      Positive = clockwise (right turn).
                                      Negative = counter-clockwise (left turn).

    Notes:
        - Gyro drift can accumulate over time. Reset gyro at start of match.
        - A small correction constant (GYRO_TURN_CORRECTION) handles overshoot.
    """
    # Wait briefly to allow gyro to settle from any previous motion
    wait(GYRO_SETTLE_TIME)

    # Read current heading
    current_angle = gyro.angle()

    # Determine error (how many degrees we still need to turn)
    error = target_angle_deg - current_angle

    # Choose turn direction based on sign of error
    if error > 0:
        # Need to turn right (clockwise)
        while gyro.angle() < (target_angle_deg - GYRO_TURN_CORRECTION):
            robot.drive(0, 80)   # turn in place at 80 deg/s
        stop_robot()
    elif error < 0:
        # Need to turn left (counter-clockwise)
        while gyro.angle() > (target_angle_deg + GYRO_TURN_CORRECTION):
            robot.drive(0, -80)  # turn in place at -80 deg/s
        stop_robot()

    # Final settle
    wait(GYRO_SETTLE_TIME)


def reset_gyro():
    """
    Resets the gyro sensor to zero.
    Must be called at the very start of each match while the robot is still.
    Also call after any long movement sequence to prevent drift build-up.
    """
    gyro.reset_angle(0)
    wait(300)  # Allow gyro to stabilise
    ev3.speaker.beep()  # Audio cue: gyro reset done