#!/usr/bin/env python3

import time
import socket
import threading

from ev3dev2.motor import LargeMotor, OUTPUT_A

HOST = "D0:65:78:B8:81:29"
PORT = 4

MAX_ANGLE = 450

STOP_GAIN = 1.5
MAX_DUTY = 75

CONTROL_INTERVAL = 0.01
SEND_INTERVAL = 0.02

motor = LargeMotor(OUTPUT_A)

running = threading.Event()
running.set()

angle = 0


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def calculate_duty(angle):
    if angle > MAX_ANGLE:
        error = angle - MAX_ANGLE

    elif angle < -MAX_ANGLE:
        error = angle + MAX_ANGLE

    else:
        return 0

    duty = -STOP_GAIN * error

    return int(clamp(duty, -MAX_DUTY, MAX_DUTY))


def send_data():
    try:
        with socket.socket(
            socket.AF_BLUETOOTH,
            socket.SOCK_STREAM,
            socket.BTPROTO_RFCOMM
        ) as s:

            s.settimeout(2)
            s.connect((HOST, PORT))

            print("Bluetooth connected")

            while running.is_set():
                message = "W:{}\n".format(angle)
                s.sendall(message.encode())

                time.sleep(SEND_INTERVAL)

    except OSError as e:
        print("Bluetooth error:", e)

    finally:
        running.clear()


def main():
    global angle

    motor.position = 0
    motor.stop(stop_action="coast")

    sender = threading.Thread(
        target=send_data,
        daemon=True
    )
    sender.start()

    wall_active = False

    try:
        while running.is_set():
            angle = motor.position

            if abs(angle) > MAX_ANGLE:
                duty = calculate_duty(angle)

                if not wall_active:
                    motor.run_direct(duty_cycle_sp=duty)
                    wall_active = True
                else:
                    motor.duty_cycle_sp = duty

            elif wall_active:
                motor.stop(stop_action="coast")
                wall_active = False

            time.sleep(CONTROL_INTERVAL)

    except KeyboardInterrupt:
        pass

    finally:
        running.clear()
        motor.stop(stop_action="coast")


if __name__ == "__main__":
    main()