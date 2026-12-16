
import time

from ev3dev2.motor import MoveTank, OUTPUT_A, OUTPUT_B
from ev3dev2.sensor import INPUT_1, INPUT_2, INPUT_3
from ev3dev2.sensor.lego import ColorSensor, UltrasonicSensor


tank = MoveTank(OUTPUT_A, OUTPUT_B)

color_front = ColorSensor(INPUT_1)
color_ground = ColorSensor(INPUT_2)
ultrasonic = UltrasonicSensor(INPUT_3)


COLOR_TARGET = 5
COLOR_ZONE = 3

SPEED = 35
CRAWL_SPEED = 15
REVERSE_SPEED = -12
TURN_SPEED = 25

OBSTACLE_DISTANCE = 20
INSPECT_DISTANCE = 5

COLOR_READS = 5
COLOR_CONFIRMATIONS = 3

OBSTACLE_TRIGGER_COUNT = 3

MAX_APPROACH_STEPS = 12
APPROACH_INTERVAL = 0.25


current_motion = None


def stop():
    global current_motion

    if current_motion != "stop":
        tank.off()
        current_motion = "stop"


def move(left, right):
    global current_motion

    motion = (left, right)

    if current_motion != motion:
        tank.on(left, right)
        current_motion = motion


def turn_away():
    global current_motion

    current_motion = None
    tank.on_for_rotations(TURN_SPEED, -TURN_SPEED, 0.65)
    current_motion = None


def retreat():
    global current_motion

    current_motion = None
    tank.on_for_seconds(REVERSE_SPEED, REVERSE_SPEED, 0.4)
    current_motion = None


def check_target():
    red_count = 0

    for _ in range(COLOR_READS):
        if color_front.color == COLOR_TARGET:
            red_count += 1

        time.sleep(0.03)

    print("Red readings:", red_count, "/", COLOR_READS)

    return red_count >= COLOR_CONFIRMATIONS


def avoid_forbidden_zone():
    print("Forbidden zone detected.")

    stop()
    time.sleep(0.2)

    retreat()
    turn_away()


def confirm_target():
    stop()

    if check_target():
        print("TARGET FOUND!")
        return True

    print("Target not confirmed.")
    return False


def inspect_obstacle():
    print("Object detected. Starting inspection.")

    stop()
    time.sleep(0.2)

    if color_ground.color == COLOR_ZONE:
        avoid_forbidden_zone()
        return False

    if confirm_target():
        return True

    move(CRAWL_SPEED, CRAWL_SPEED)

    for _ in range(MAX_APPROACH_STEPS):
        time.sleep(APPROACH_INTERVAL)

        if color_ground.color == COLOR_ZONE:
            stop()
            avoid_forbidden_zone()
            return False

        distance = ultrasonic.distance_centimeters

        if distance <= INSPECT_DISTANCE:
            break

        if color_front.color == COLOR_TARGET:
            if confirm_target():
                return True

            move(CRAWL_SPEED, CRAWL_SPEED)

    stop()

    if confirm_target():
        return True

    print("Not a target. Avoiding obstacle.")

    retreat()
    turn_away()

    return False


def main():
    print("Search started.")

    obstacle_counter = 0

    try:
        while True:
            ground_color = color_ground.color
            distance = ultrasonic.distance_centimeters

            if ground_color == COLOR_ZONE:
                obstacle_counter = 0
                avoid_forbidden_zone()

            elif distance <= OBSTACLE_DISTANCE:
                obstacle_counter += 1

                if obstacle_counter >= OBSTACLE_TRIGGER_COUNT:
                    obstacle_counter = 0

                    if inspect_obstacle():
                        break

            else:
                obstacle_counter = 0
                move(SPEED, SPEED)
                time.sleep(0.05)

    except KeyboardInterrupt:
        pass

    finally:
        stop()


if __name__ == "__main__":
    main()
