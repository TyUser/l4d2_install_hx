#!/usr/bin/env python3

# SPDX-License-Identifier: GPL-3.0-only
# github.com/TyUser/l4d2_install_hx
#
# chmod +x l4d2_cron.py
# python3 ./l4d2_cron.py
#

import os
import socket
import sys
import time

# Port l4d2 сервера. По умолчанию 27015
sg_port = 27015

#
current_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(current_dir)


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
def check_l4d2():
    if not os.path.exists("steamcmd"):
        log_message("ERROR: ./l4d2_install.sh script or SteamCMD missing")
        return False

    if os.path.isfile("l4d2.lock"):
        log_message("Exit", False)
        return False

    return True


#
def get_server_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(3)
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except (socket.timeout, OSError):
            return "127.0.0.1"


#
def check_and_create_ip():
    filename = "server_ip"
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                return f.read().strip()
        except OSError:
            pass

    ip = get_server_ip()
    with open(filename, "w") as f:
        f.write(ip)
    return ip


#
def l4d2_server(ip, port):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(5)
        try:
            s.connect((ip, port))
            s.sendto(b"\xff\xff\xff\xffTSource Engine Query\0", (ip, port))
            s.recv(32)
            return True
        except (socket.timeout, ConnectionError):
            return False


#
def l4d2_live(ip, port):
    if l4d2_server(ip, port):
        return True
    else:
        time.sleep(8)
        if l4d2_server(ip, port):
            return True

    time.sleep(8)
    if l4d2_server(ip, port):
        return True

    return False


#
def l4d2_setup_symlink():
    src = os.path.abspath("steamcmd/linux32/steamclient.so")
    dst = os.path.expanduser("~/.steam/sdk32/steamclient.so")

    if not os.path.exists(src):
        return

    if os.path.lexists(dst):
        return

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        os.symlink(src, dst)
        log_message(f"Symbolic link created: {src} -> {dst}")
    except OSError as e:
        log_message(f"ERROR: Failed to create symlink: {e}")


#
if __name__ == "__main__":
    if check_l4d2():
        ip = check_and_create_ip()
        if l4d2_live(ip, sg_port):
            log_message("OK", False)
        else:
            l4d2_setup_symlink()
            log_message("Cron restart & start & update")
            script_path = os.path.join(current_dir, "l4d2_restart.py")
            os.system(f'"{sys.executable}" "{script_path}"')
