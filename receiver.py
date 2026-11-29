import time
import socket
import threading

import vgamepad as vg

HOST = "D0:65:78:B8:81:29"
PORT = 4

MAX_ANGLE = 450
UPDATE_INTERVAL = 0.01
TIMEOUT = 0.5

gamepad = vg.VX360Gamepad()

lock = threading.Lock()

state = {
    "wheel": 0.0,
    "gas": 0.0,
    "brake": 0.0,

    "wheel_time": 0.0,
    "pedals_time": 0.0
}


def clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def process_message(message):
    parts = message.strip().split(":")

    try:
        with lock:
            if parts[0] == "W" and len(parts) == 2:
                angle = float(parts[1])

                state["wheel"] = clamp(
                    angle / MAX_ANGLE,
                    -1.0,
                    1.0
                )

                state["wheel_time"] = time.monotonic()

            elif parts[0] == "P" and len(parts) == 3:
                gas = float(parts[1])
                brake = float(parts[2])

                state["gas"] = clamp(gas, 0.0, 1.0)
                state["brake"] = clamp(brake, 0.0, 1.0)

                state["pedals_time"] = time.monotonic()

    except ValueError:
        print("Invalid message:", message)


def handle_client(conn, addr):
    print("Connected:", addr)

    try:
        with conn:
            with conn.makefile("r", encoding="utf-8") as stream:
                for message in stream:
                    process_message(message)

    except OSError as e:
        print("Connection error:", e)

    finally:
        print("Disconnected:", addr)


def bluetooth_server():
    with socket.socket(
        socket.AF_BLUETOOTH,
        socket.SOCK_STREAM,
        socket.BTPROTO_RFCOMM
    ) as s:

        s.bind((HOST, PORT))
        s.listen(2)

        print("Waiting for EV3 connections...")

        while True:
            conn, addr = s.accept()

            threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            ).start()


def update_gamepad():
    now = time.monotonic()

    with lock:
        wheel = state["wheel"]
        gas = state["gas"]
        brake = state["brake"]

        if now - state["wheel_time"] > TIMEOUT:
            wheel = 0.0

        if now - state["pedals_time"] > TIMEOUT:
            gas = 0.0
            brake = 0.0

    gamepad.left_joystick_float(
        x_value_float=wheel,
        y_value_float=0.0
    )

    gamepad.right_trigger_float(
        value_float=gas
    )

    gamepad.left_trigger_float(
        value_float=brake
    )

    gamepad.update()


def main():
    threading.Thread(
        target=bluetooth_server,
        daemon=True
    ).start()

    try:
        while True:
            update_gamepad()
            time.sleep(UPDATE_INTERVAL)

    except KeyboardInterrupt:
        pass

    finally:
        gamepad.reset()
        gamepad.update()


if __name__ == "__main__":
    main()