#!/usr/bin/python3
"""Control a Shelly relay through Shelly Cloud (Gen1 and Gen2+/Gen3 devices).

Credentials are read from shelly.ini next to this script, so they never appear
on the command line (Home Assistant logs the full command when it fails).
"""
import argparse
import configparser
import os
import sys
from datetime import datetime

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "shelly.ini")

parser = argparse.ArgumentParser()
parser.add_argument("-c", "--command", required=True,
                    choices=["relay_state", "cloud_state", "on", "off"])
args = parser.parse_args()

auth_key = None
log_file = None


def fail(msg):
    """Print an error to stderr (optionally also to log_file) and exit 1.

    Home Assistant only logs the exit code, not stderr, so log_file is the
    easiest way to see why a command failed. The auth key is always masked.
    """
    if auth_key:
        msg = msg.replace(auth_key, "***")
    print(msg, file=sys.stderr)
    if log_file:
        try:
            mode = "w" if os.path.exists(log_file) and os.path.getsize(log_file) > 100_000 else "a"
            with open(log_file, mode) as f:
                f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} -c {args.command}: {msg}\n")
        except OSError:
            pass
    sys.exit(1)


cfg = configparser.ConfigParser()
if not cfg.read(CONFIG):
    fail(f"config file not found: {CONFIG}")
try:
    section = cfg["shelly"]
    server = section["server"].rstrip("/")
    device_id = section["id"]
    auth_key = section["auth_key"]
except KeyError as e:
    fail(f"missing key in config: {e}")
log_file = section.get("log_file")
if log_file and not os.path.isabs(log_file):
    log_file = os.path.join(HERE, log_file)


def post(path, data):
    try:
        return requests.post(f"{server}{path}", data=data, timeout=10)
    except requests.RequestException as e:
        fail(f"connection error: {type(e).__name__}")


def get_state(state):
    resp = post("/device/status", {"id": device_id, "auth_key": auth_key})
    try:
        body = resp.json()
    except ValueError:
        fail(f"HTTP {resp.status_code}: response is not JSON")
    data = body.get("data") or {}
    if state == "cloud_state":
        print(data.get("online", False))
        return
    status = data.get("device_status")
    if not status:
        fail(f"no device_status (HTTP {resp.status_code}, online={data.get('online')}, "
             f"isok={body.get('isok')}, errors={str(body.get('errors'))[:300]})")
    if "relays" in status:        # Gen1
        print(status["relays"][0]["ison"])
    elif "switch:0" in status:    # Gen2+ / Gen3
        print(status["switch:0"]["output"])
    else:
        fail(f"unknown device_status format, keys: {sorted(status)}")


def control(command):
    resp = post("/device/relay/control",
                {"channel": 0, "turn": command, "id": device_id, "auth_key": auth_key})
    if resp.status_code != 200:
        fail(f"HTTP {resp.status_code} on control: {resp.text[:300]}")


if args.command in ("relay_state", "cloud_state"):
    get_state(args.command)
else:
    control(args.command)
