#!/usr/bin/env pybricks-micropython

""" 
PORT LAYOUT SUMMARY:
Motor Port A  -> Left drive motor
Motor Port B  -> Kicker/flick motor (shoots ball over barrier)
Motor Port C  -> Ball holder/trap motor (grabs/holds ball for kick)
Motor Port D  -> Right drive motor
Sensor Port S1 -> Left light sensor (line following)
Sensor Port S2 -> Pixy camera (detects orange + purple balls)
Sensor Port S3 -> Right light sensor (line following)
Sensor Port S4 -> Gyro sensor (accurate turns) 
"""

from pybricks.ev3devices import (Motor, ColorSensor, GyroSensor)
from pybricks.parameters import Port, Direction, Stop, Color, Button

# --- DRIVE MOTORS ---
# Left motor on Port A. Positive = forward rotation.
left_motor = Motor(Port.A)

# Right motor on Port D. Because it is on the right side and physically mirrored,
# we invert its direction so both motors "forward" means the robot goes forward.
right_motor = Motor(Port.D, positive_direction=Direction.COUNTERCLOCKWISE)

# --- MECHANISM MOTORS ---
# Kicker motor on Port B.
# This motor swings/flicks the arm to shoot the ball over the barrier.
kicker_motor = Motor(Port.B)

# Holder motor on Port C.
# This motor closes/opens the trap to hold the ball in place before kicking.
holder_motor = Motor(Port.C)

# --- SENSORS ---
# Left colour/light sensor on Port S1 (used for line following on left side)
left_light = ColorSensor(Port.S1)

# Right colour/light sensor on Port S3 (used for line following on right side)
right_light = ColorSensor(Port.S3)

# Gyro sensor on Port S4 (used for precise turns)
# The gyro must be completely still during initialisation.
gyro = GyroSensor(Port.S4)
