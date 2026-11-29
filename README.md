# TradePilot Android (Paper Trading Demo)

A Kivy-based Android trading-control UI with manual BUY/SELL, simulated automatic mode,
virtual balance, stop-loss/take-profit exits, and local SQLite trade history.

## Safety and scope
- This project is a **paper-trading simulator**. It generates randomized demo prices/signals.
- It does not connect to a broker, exchange, wallet, or real account.
- It does not place real-money orders.
- The demo auto-signal is random and is not a strategy or financial advice.
- Do not use the displayed results to make investment decisions.

## Run on a computer
Python 3.10+ recommended:
```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install kivy
python main.py
```

## Build APK (Ubuntu 22.04/24.04 or WSL2 Ubuntu)
Install system dependencies (Buildozer's current docs):
```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-venv \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
  cmake libffi-dev libssl-dev automake
```
Create an environment and install Buildozer:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools
python -m pip install buildozer cython==0.29.34
buildozer -v android debug
```
APK output is placed in `bin/`.

## Termux on Android: important limitation
The official Buildozer toolchain targets Linux/macOS (or Linux under WSL2); native Termux is not an officially supported build host. Use Termux to manage the project and submit it to a Linux build machine / GitHub Actions. A proot Ubuntu environment may work on some devices, but is not guaranteed and can fail due to Android/ARM host-toolchain limitations.

Basic Termux project setup:
```bash
pkg update -y && pkg upgrade -y
pkg install -y python git unzip openssh
termux-setup-storage
mkdir -p ~/TradePilot && cd ~/TradePilot
# Copy TradePilot project ZIP into Download, then:
unzip ~/storage/downloads/TradePilot_Android.zip
```

## Build from GitHub Actions
1. Create a GitHub repository and upload the project contents.
2. The included `.github/workflows/android.yml` builds a debug APK on an Ubuntu runner.
3. Open the repository's Actions tab, run the workflow, and download the `TradePilot-debug-apk` artifact.
4. Install the APK on your phone (allow installation from that source when Android asks).

## Risk controls
The simulator uses a fixed 1% virtual-balance notional allocation per position and configurable percentage exits.
This is example behavior only, not a recommendation. The app does not persist an open position after process restart.
