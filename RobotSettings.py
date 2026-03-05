#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick
from pybricks.robotics import DriveBase
from PortsInit import left_motor, right_motor  # Imports all the motors and sensors from portsInit.py


# EV3 Brick (main controller with screen, buttons, speaker)
ev3 = EV3Brick()


# --- DRIVE BASE ---
# DriveBase combines both motors into one controller.
# WHEEL_DIAMETER and AXLE_TRACK must be measured precisely on your robot (in mm).
WHEEL_DIAMETER = 56    # <-- ADJUST: diameter of your drive wheels in mm
AXLE_TRACK = 118       # <-- ADJUST: distance between the two wheel contact points in mm


robot = DriveBase(left_motor, right_motor,
                  wheel_diameter=WHEEL_DIAMETER,
                  axle_track=AXLE_TRACK)

# Set default drive speed and turn rate
robot.settings(straight_speed=200,    # mm/s forward speed (default)
               straight_acceleration=400,
               turn_rate=90,          # deg/s turning speed
               turn_acceleration=180)
