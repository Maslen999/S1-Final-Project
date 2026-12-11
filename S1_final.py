from gpiozero import RGBLED, Button
from signal import pause
from colorzero import Color
from time import sleep
import tm1637, time, random, threading

led = RGBLED(red=21, green=20, blue=16)
button = Button(18, bounce_time=0.05)
display = tm1637.TM1637(clk=26, dio=19)
display.brightness(7)

is_spinning = False

def render_slots(locked_digits, active_digit=None):
    slots = [str(d) for d in locked_digits]
    if active_digit is not None and len(slots) < 4:
        slots.append(str(active_digit))
    while len(slots) < 4:
        slots.append(str(0))
    display.show("".join(slots[:4]))

def spin_animation(final_digits):
    for locked_count in range(4):
        for _ in range(10):
            shown = [
                str(final_digits[v]) if v < locked_count else str(random.randint(0, 9))
                for v in range(4)
            ]
            display.show("".join(shown))
            sleep(0.05)

    final_str = "".join(str(a) for a in final_digits)
    display.show(final_str)

    if len(set(final_digits)) == 1:
        print("JACKPOT!")
        print()
        update_color()

def gamble():
    global is_spinning
    if is_spinning:
        return
    is_spinning = True
    try:
        final_digits = [random.randint(0, 9) for _ in range(4)]
        spin_animation(final_digits)
    finally:
        sleep(0.2)
        is_spinning = False

def rigged():
    global b
    global is_spinning
    if is_spinning:
        return
    is_spinning = True
    try:
        win_probability = int(b)/100
        if random.random() < win_probability:
            x = random.randint(0, 9)
            final_digits = [x, x, x, x]
        else:
            final_digits = [random.randint(0, 9) for _ in range(4)]
        spin_animation(final_digits)
    finally:
        sleep(0.2)
        is_spinning = False

skill_state = {
    "locked": [],
    "current": 0,
    "active": False,
    "pause_until": 0.0
}

def _run_skill_loop():
    try:
        render_slots(skill_state["locked"], skill_state["current"])
        last_step = time.monotonic()
        step_delay = random.uniform(0.07, 0.15)

        while skill_state["active"]:
            now = time.monotonic()

            if now < skill_state["pause_until"]:
                last_step = now
                time.sleep(0.01)
                continue

            if now - last_step >= step_delay:
                skill_state["current"] = (skill_state["current"] + 1) % 10
                last_step = now
                step_delay = random.uniform(0.07, 0.15)
                render_slots(skill_state["locked"], skill_state["current"])

            time.sleep(0.01)

        final_str = "".join(str(d) for d in skill_state["locked"])
        display.show(final_str)

        if len(set(skill_state["locked"])) == 1:
            print("JACKPOT!")
            update_color()

    finally:
        sleep(0.2)
        button.when_pressed = skill


def lock_digit():
    if not skill_state["active"]:
        return

    skill_state["locked"].append(skill_state["current"])

    if len(skill_state["locked"]) >= 4:
        skill_state["active"] = False
        render_slots(skill_state["locked"])
    else:
        skill_state["current"] = 0
        skill_state["pause_until"] = time.monotonic() + random.uniform(0.15, 0.45)
        render_slots(skill_state["locked"], skill_state["current"])


def skill():
    if skill_state["active"]:
        return

    skill_state["locked"] = []
    skill_state["current"] = 0
    skill_state["pause_until"] = 0.0
    skill_state["active"] = True
    button.when_pressed = lock_digit

    threading.Thread(target=_run_skill_loop, daemon=True).start()

def update_color(cycles=3, steps_per_cycle=200, delay=0.02):
    try:
        for _ in range(cycles):
            for step in range(steps_per_cycle):
                hue = step / steps_per_cycle
                led.color = Color.from_hsv(hue, 1.0, 1.0).rgb
                sleep(delay)
    finally:
        led.off()

def do_print():
    print("button pressed registered")

a = input("Gamble, Rigged, or Skill? ")
a = a.lower().strip(",.!? ")
while True:
    if a == "gamble" or a == "1":
        print("")
        print("Gamble program active")
        button.when_pressed = gamble
        break
    elif a == "rigged" or a == "2":
        b = input("What % chance of winning do you want? ")
        b = b.lower().strip(",.!? ")
        while True:
            if b.isdigit():
                if 0 <= int(b) <= 100:
                    print("")
                    print("Rigged program active")
                    button.when_pressed = rigged
                    break
                else:
                    b = input("Out of range. Please enter a number between 0 and 100. ")
                    continue
            else:
                b = input("Invalid input. Please enter a number between 0 and 100. ")
                continue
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
    print("Press the button to start")
    print("Press ctrl + c to stop")
    print("")
    pause()

except KeyboardInterrupt:
    print()
    print("Resetting...")
    display.write([0, 0, 0, 0])