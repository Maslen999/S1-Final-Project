from gpiozero import RGBLED, Button
from signal import pause
from colorzero import Color
from time import sleep
import tm1637, time, random

led = RGBLED(red=21, green=20, blue=16)
button = Button(18, bounce_time=0.05)
display = tm1637.TM1637(clk=26, dio=19)

is_spinning = False

def gamble():
    global is_spinning
    if is_spinning:
        return

    is_spinning = True
    try:
        final_digits = [random.randint(0, 9) for u in range(4)]
        for locked_count in range(4):
            for u in range(10):
                shown = []
                for v in range(4):
                    if v < locked_count:
                        shown.append(str(final_digits[v]))
                    else:
                        shown.append(str(random.randint(0, 9)))
                display.show("".join(shown))
                sleep(0.05)

        final_str = "".join(str(a) for a in final_digits)
        display.show(final_str)

        if len(set(final_digits)) == 1:
            print("")
            print("JACKPOT!")
            update_color()
    finally:
        sleep(.2)
        is_spinning = False

def rigged():
    button.when_pressed = None
    try:
        win_probability = 0.33

        if random.random() < win_probability:
            x = random.randint(0, 9)
            final_digits = [x, x, x, x]
        else:
            final_digits = [random.randint(0, 9) for u in range(4)]

        for locked_count in range(4):
            for u in range(10):
                shown = []
                for v in range(4):
                    if v < locked_count:
                        shown.append(str(final_digits[v]))
                    else:
                        shown.append(str(random.randint(0, 9)))
                display.show("".join(shown))
                sleep(0.05)

        final_str = "".join(str(a) for a in final_digits)
        display.show(final_str)

        if len(set(final_digits)) == 1:
            print("")
            print("JACKPOT!")
            update_color()
    finally:
        sleep(.2)
        button.when_pressed = rigged

dimport random
import time
from gpiozero import Button
from signal import pause

button = Button(17, bounce_time=0.15)
final_digits = []


def wait_for_press_while_cycling(locked_digits, step_delay=0.1, poll_interval=0.02):
    """Cycle the next digit (0-9) every step_delay seconds until button is pressed."""
    current_digit = 0
    last_step = time.monotonic()

    while True:
        now = time.monotonic()
        if now - last_step >= step_delay:
            current_digit = (current_digit + 1) % 10
            last_step = now

            preview = [str(d) for d in locked_digits] + [str(current_digit)]
            while len(preview) < 4:
                preview.append(str(random.randint(0, 9)))
            display.show("".join(preview))

        if button.is_pressed:
            # Wait for release so holding the button doesn't immediately lock the next digit
            button.wait_for_release()
            return current_digit

        time.sleep(poll_interval)


def skill():
    final_digits.clear()

    for _ in range(4):
        chosen = wait_for_press_while_cycling(final_digits, step_delay=0.1)
        final_digits.append(chosen)
        display.show("".join(str(d) for d in final_digits).ljust(4, "-"))

    final_str = "".join(str(d) for d in final_digits)
    display.show(final_str)

    if len(set(final_digits)) == 1:
        print("")
        print("JACKPOT!")
        update_color()

def update_color():
    cycles = 3
    steps_per_cycle = 200
    delay = 0.02

    for _ in range(cycles):
        for step in range(steps_per_cycle):
            hue = step / steps_per_cycle
            led.color = Color.from_hsv(hue, 1.0, 1.0).rgb
            sleep(delay)
    led.off()

def do_print():
    print("button pressed registered")

a = input("Gamble. Rigged or Skill? ")
a = a.lower().strip(",.!? ")
while True:
    if a == "gamble" or a == "1":
        print("")
        print("Gamble program active")
        button.when_pressed = gamble
        break
    elif a == "rigged" or a == "2":
        print("")
        print("Rigged program active")
        button.when_pressed = rigged
        break
    elif a == "skill" or a == "3":
        print("")
        print("Skill program active")
        button.when_pressed = skill
        break
    else:
        a = input("Invalid input. Please enter the name or number of a program. ")
        continue

try:
    print("")
    print("Press the button to spin")
    print("Press ctrl + c to stop")
    pause()

except KeyboardInterrupt:
    print()
    print("Resetting...")
    display.write([0, 0, 0, 0])