#!/usr/bin/env python3

# SPDX-License-Identifier: GPL-3.0-only
# github.com/TyUser/l4d2_install_hx
#
# chmod +x l4d2_restart.py
# python3 ./l4d2_restart.py
#

import os
import random
import sys
import time

# port l4d2 сервера
sg_port = 27015

# Максимальное количество игроков l4d2 сервера
sg_max_players = 18

# sg_taskset = "taskset -c 1"
sg_taskset = ""
#
os.chdir(os.path.dirname(os.path.abspath(__file__)))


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
def l4d2_authorization():
    filename = "authorization.txt"
    anonymous = "anonymous"

    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                return f.read().strip()
        except OSError:
            return anonymous

    try:
        with open(filename, "w") as f:
            f.write(anonymous)
    except OSError:
        pass

    return anonymous


#
def l4d2_map_rand():
    maps = ["c1m1_hotel", "c2m1_highway", "c3m1_plankcountry", "c4m1_milltown_a", "c5m1_waterfront", "c6m1_riverbank", "c7m1_docks", "c8m1_apartment",
            "c9m1_alleys", "c10m1_caves", "c11m1_greenhouse", "c12m1_hilltop", "c13m1_alpinecreek", "c14m1_junkyard", ]
    return random.choice(maps)


#
def l4d2_restart_update():
    try:
        l4d2_screen_stop()
        time.sleep(4)
        os.system(f"./steamcmd/steamcmd.sh +force_install_dir ./l4d2/ +login {l4d2_authorization()} +app_update 222860 validate +quit")
        time.sleep(2)
        os.system(
            f"screen -dmS l4d2 {sg_taskset} ./steamcmd/l4d2/srcds_run -game left4dead2 -port {sg_port} +map {l4d2_map_rand()} -maxplayers {sg_max_players} -secure +sv_lan 0 -tickrate 66")
    except Exception as e:
        log_message(f"ERROR: l4d2_restart_update {e}")


#
if __name__ == "__main__":
    open("l4d2.lock", "w").close()

    if os.path.exists("steamcmd"):
        log_message("Restart & start & update")
        l4d2_restart_update()
    else:
        log_message("ERROR: ./l4d2_install.sh script or SteamCMD missing")

    os.remove("l4d2.lock")
