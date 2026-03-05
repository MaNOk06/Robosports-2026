#!/usr/bin/env pybricks-micropython

# PROGRAM ENTRY POINT
# The robot waits for the centre button to be pressed before starting.
# This represents the judge pressing the start button.
# Only ONE button press is allowed per the rules (rule 6.18).

from MainStrategy import run_attack_sequence
from pybricks.parameters import Button
from RobotSettings import ev3
from BasicMovement import stop_robot
from PortsInit import holder_motor, kicker_motor
from pybricks.tools import wait

def main():
    """
    Entry point. Waits for button press, then runs the attack sequence.
    Handles any unexpected errors gracefully.
    """
    # Display ready message on EV3 screen
    ev3.screen.clear()
    ev3.screen.print("WRO Double Tennis")
    ev3.screen.print("Press CENTER")
    ev3.screen.print("to START")

    # Wait for the centre button (the start button per rule 6.18)
    while True:
        if Button.CENTER in ev3.buttons.pressed():
            break
        wait(10)

    ev3.speaker.beep(frequency=800, duration=200)  # Start beep

    # Run main match strategy
    try:
        run_attack_sequence()
    except Exception as e:
        # Safety: if anything goes wrong, stop all motors immediately
        stop_robot()
        holder_motor.stop()
        kicker_motor.stop()
        ev3.screen.clear()
        ev3.screen.print("ERROR:")
        ev3.screen.print(str(e))
        ev3.speaker.beep(frequency=200, duration=500)


# Run the program
main()

