#!/usr/bin/env python3

# SPDX-License-Identifier: GPL-3.0-only
# github.com/TyUser/l4d2_install_hx
#
# chmod +x l4d2_stop.py
# python3 ./l4d2_stop.py
#

import os
import sys
import time


#
def log_message(message, log_time=True):
    timestamp = time.strftime("[%Y-%m-%d %H:%M:%S]")
    with open("l4d2.log", "a", encoding="utf-8") as f:
        if log_time:
            f.write(f"{timestamp} {message}\n")
        else:
            f.write(f"{message}\n")


#
if not sys.platform.startswith("linux"):
    log_message("ERROR: Script only works on Linux systems")
    sys.exit(1)


#
def l4d2_screen_stop():
    cmd = "ps -aef | grep -i '%s' | grep -v 'grep' | awk '{ print $2 }' > /tmp/hx_d"
    os.system(cmd % "screen -dmS")
    with open("/tmp/hx_d") as f:
        for line in f:
            os.system("screen -r {}.l4d2 -X quit".format(line.rstrip("\n")))


#
if __name__ == "__main__":
    open("l4d2.lock", "w").close()
    l4d2_screen_stop()
    log_message("Stop")
