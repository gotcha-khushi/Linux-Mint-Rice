#!/usr/bin/env python3

import platform
import shutil
import sys
import time
from pathlib import Path


def cpu_usage():
    def read_cpu_times():
        with open("/proc/stat", encoding="ascii") as stat_file:
            fields = stat_file.readline().split()
        if not fields or fields[0] != "cpu":
            raise RuntimeError("Could not read aggregate CPU statistics from /proc/stat")
        values = [int(value) for value in fields[1:]]
        if len(values) < 5:
            raise RuntimeError("Incomplete aggregate CPU statistics in /proc/stat")
        return sum(values[:8]), values[3] + values[4]

    total_before, idle_before = read_cpu_times()
    time.sleep(0.25)
    total_after, idle_after = read_cpu_times()
    total_delta = total_after - total_before
    if total_delta <= 0:
        raise RuntimeError("No CPU time elapsed while sampling")
    usage = (total_delta - (idle_after - idle_before)) / total_delta * 100
    return f"{max(0, min(100, usage)):.0f}%"


def ram_usage():
    memory = {}
    with open("/proc/meminfo", encoding="ascii") as meminfo:
        for line in meminfo:
            key, value = line.split(":", 1)
            memory[key] = int(value.split()[0])

    total = memory["MemTotal"]
    available = memory["MemAvailable"]
    if total <= 0:
        raise RuntimeError("Invalid total memory reported by /proc/meminfo")
    used_percent = (total - available) / total * 100
    return f"{max(0, min(100, used_percent)):.0f}%"


def disk_usage():
    usage = shutil.disk_usage("/")
    if usage.total <= 0:
        raise RuntimeError("Invalid root filesystem size")
    used_percent = usage.used / usage.total * 100
    percent = max(0, min(100, used_percent))
    return f"{percent:.0f}"


def battery_percentage():
    batteries = [
        path
        for path in Path("/sys/class/power_supply").iterdir()
        if path.is_dir() and (path / "type").read_text(encoding="ascii").strip() == "Battery"
    ]
    if not batteries:
        return "N/A"

    for now_name, full_name in (
        ("energy_now", "energy_full"),
        ("charge_now", "charge_full"),
    ):
        now_values = [(path / now_name) for path in batteries]
        full_values = [(path / full_name) for path in batteries]
        if all(now.is_file() and full.is_file() for now, full in zip(now_values, full_values)):
            total_now = sum(int(path.read_text(encoding="ascii")) for path in now_values)
            total_full = sum(int(path.read_text(encoding="ascii")) for path in full_values)
            if total_full <= 0:
                raise RuntimeError("Invalid full battery capacity reported by power_supply")
            return f"{max(0, min(100, total_now / total_full * 100)):.0f}%"

    capacities = []
    for path in batteries:
        capacity_file = path / "capacity"
        if not capacity_file.is_file():
            raise RuntimeError(f"Battery capacity is unavailable for {path.name}")
        capacities.append(int(capacity_file.read_text(encoding="ascii")))
    return f"{max(0, min(100, sum(capacities) / len(capacities))):.0f}%"


def distro_name():
    return platform.freedesktop_os_release()["PRETTY_NAME"]


def main():
    metrics = {
        "cpu": cpu_usage,
        "ram": ram_usage,
        "disk": disk_usage,
        "battery": battery_percentage,
        "distro": distro_name,
    }
    if len(sys.argv) != 2 or sys.argv[1] not in metrics:
        raise SystemExit("Usage: system_stats.py {cpu|ram|disk|battery|distro}")
    print(metrics[sys.argv[1]]())


if __name__ == "__main__":
    main()
