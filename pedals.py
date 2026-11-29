#!/usr/bin/env python3

import time
import socket

from ev3dev2.motor import LargeMotor, MediumMotor

HOST = "D0:65:78:B8:81:29"
PORT = 4

SEND_INTERVAL = 0.02

GAS_MAX_ANGLE = 70
BRAKE_MAX_ANGLE = -70

gas_motor = MediumMotor()
brake_motor = LargeMotor()


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def normalize(angle, max_angle):
    return clamp(angle / max_angle, 0.0, 1.0)


def main():
    gas_motor.stop(stop_action="coast")
    brake_motor.stop(stop_action="coast")

    gas_motor.position = 0
    brake_motor.position = 0

    with socket.socket(
        socket.AF_BLUETOOTH,
        socket.SOCK_STREAM,
        socket.BTPROTO_RFCOMM
    ) as s:

        s.settimeout(2)
        s.connect((HOST, PORT))

        print("Bluetooth connected")

        while True:
            gas = normalize(
                gas_motor.position,
                GAS_MAX_ANGLE
            )

            brake = normalize(
                brake_motor.position,
                BRAKE_MAX_ANGLE
            )

            message = "P:{:.3f}:{:.3f}\n".format(
                gas, brake
            )
            print(message.strip(), end="\r")
            s.sendall(message.encode())

            time.sleep(SEND_INTERVAL)


if __name__ == "__main__":
    main()