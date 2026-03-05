#!/usr/bin/env pybricks-micropython 

# SECTION 7: BALL TRAPPING AND KICKING FUNCTIONS
# The holder motor (Port C) traps the ball.
# The kicker motor (Port B) flicks/kicks the ball over the barrier.

from BasicMovement import stop_robot, move_backward
from PortsInit import holder_motor, kicker_motor
from RobotSettings import ev3, robot
from LineFollowing import BARRIER_APPROACH_DISTANCE, HOLDER_CLOSE_ANGLE, KICKER_SWING_ANGLE, HOLDER_SPEED, KICKER_SPEED
from pybricks.parameters import Stop
from pybricks.tools import wait


def open_holder():
    """
    Opens the ball holder/trap so the robot can scoop up a ball.
    Rotates the holder motor to its open (release) position.
    """
    holder_motor.run_angle(HOLDER_SPEED, -HOLDER_CLOSE_ANGLE,
                           then=Stop.HOLD, wait=True)


def close_holder():
    """
    Closes the ball holder/trap to secure the ball before kicking.
    Rotates the holder motor to its closed (grip) position.
    """
    holder_motor.run_angle(HOLDER_SPEED, HOLDER_CLOSE_ANGLE,
                           then=Stop.HOLD, wait=True)


def kick_ball():
    """
    Executes the kicker flick sequence to shoot the ball over the barrier.

    Sequence:
    1. Wind back kicker arm (cock position)
    2. Release with high speed swing (kick)
    3. Return arm to neutral (ready for next ball)

    The holder motor releases just before the kick so the ball is free to fly.
    """
    # Step 1: Make sure holder is closed (ball secured)
    close_holder()
    wait(200)

    # Step 2: Wind back kicker arm to ready position
    kicker_motor.run_angle(KICKER_SPEED, -KICKER_SWING_ANGLE,
                           then=Stop.HOLD, wait=True)
    wait(100)  # Brief pause at cocked position

    # Step 3: Open holder just as kick begins (free the ball)
    open_holder()
    wait(50)

    # Step 4: Release kicker at full speed — this is the actual kick
    kicker_motor.run_angle(KICKER_SPEED, KICKER_SWING_ANGLE,
                           then=Stop.HOLD, wait=True)

    wait(300)  # Allow ball to clear before next action

    # Step 5: Return kicker to neutral position (ready for next ball)
    kicker_motor.run_angle(KICKER_SPEED // 2, -KICKER_SWING_ANGLE,
                           then=Stop.HOLD, wait=True)

    ev3.speaker.beep(frequency=1000, duration=100)  # Audio cue: kick done


def trap_and_kick():
    """
    Full sequence: approach ball, trap it, position at barrier, kick it over.

    This is the main high-level action called once the robot is aligned
    with an orange ball using the camera.

    Sequence:
    1. Open holder
    2. Drive forward slowly to scoop the ball into holder
    3. Close holder to secure ball
    4. Drive to barrier shooting position
    5. Execute kick
    """
    ev3.screen.print("Trapping ball...")

    # Step 1: Open holder to receive ball
    open_holder()
    wait(200)

    # Step 2: Slowly drive forward to scoop the ball up
    # The robot drives a short distance to push ball into holder
    robot.settings(straight_speed=100)
    robot.straight(80)   # <-- ADJUST: distance to scoop ball into holder (mm)
    wait(100)

    # Step 3: Close holder to secure ball
    close_holder()
    wait(300)

    ev3.screen.print("Driving to barrier...")

    # Step 4: Drive forward to barrier shooting position
    # BARRIER_APPROACH_DISTANCE is the remaining distance to the barrier
    robot.settings(straight_speed=150)
    robot.straight(BARRIER_APPROACH_DISTANCE)
    stop_robot()
    wait(200)

    # Step 5: Kick the ball over the barrier
    ev3.screen.print("Kicking!")
    kick_ball()

    # Step 6: Back up to re-enter field for next ball
    move_backward(200)
    wait(200)