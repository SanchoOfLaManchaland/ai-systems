#!/usr/bin/env python3
"""Збирає характеристики ПК для розділу 1.1 звіту (CPU, RAM, GPU/VRAM).
Пропускну здатність пам'яті скрипт визначити не може: візьміть її зі специфікації
вашого процесора чи відеокарти (сайт виробника, ark.intel.com, techpowerup.com) і запишіть джерело."""
import ctypes, os, platform, re, subprocess, sys


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=15, shell=isinstance(cmd, str)).stdout.strip()
    except Exception:
        return ""


def cpu_name():
    system = platform.system()
    if system == "Windows":
        out = run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"])
        return out or platform.processor()
    if system == "Darwin":
        return run(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor()
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def ram_gb():
    system = platform.system()
    try:
        if system == "Windows":
            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
            ms = MS(); ms.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
            return ms.ullTotalPhys / 1024**3, ms.ullAvailPhys / 1024**3
        if system == "Darwin":
            return int(run(["sysctl", "-n", "hw.memsize"])) / 1024**3, None
        info = open("/proc/meminfo").read()
        total = int(re.search(r"MemTotal:\s+(\d+)", info).group(1)) / 1024**2
        avail = int(re.search(r"MemAvailable:\s+(\d+)", info).group(1)) / 1024**2
        return total, avail
    except Exception:
        return None, None


def gpus():
    out = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    return [l.strip() for l in out.splitlines() if l.strip()]


total, avail = ram_gb()
print(f"ОС:         {platform.system()} {platform.release()}")
print(f"Процесор:   {cpu_name()}")
print(f"Ядра/потоки: {os.cpu_count()} (логічних)")
if total:
    print(f"RAM:        {total:.1f} GB всього" + (f", {avail:.1f} GB вільно зараз" if avail else ""))
g = gpus()
if g:
    for line in g:
        print(f"GPU (NVIDIA): {line}")
else:
    print("GPU (NVIDIA): nvidia-smi не знайдено. Для AMD/Intel/Apple дивіться Диспетчер завдань, "
          "'Про цей Mac' або specs виробника.")
print("\nПропускна здатність пам'яті (GB/s): візьміть зі специфікації й запишіть джерело (посилання).")
