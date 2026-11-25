#!/usr/bin/env python3

from time import sleep

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B, SpeedPercent, MoveTank
from ev3dev2.sensor import INPUT_1
from ev3dev2.sensor.lego import TouchSensor
from ev3dev2.led import Leds

motor = LargeMotor()

# motor.wait(False)
motor.on_to_position(speed=100, position=90)
print("Max rpm: ", motor.max_rpm)
print("Count per rot: ", motor.count_per_rot)
motor.wait_until_not_moving()
while True: pass