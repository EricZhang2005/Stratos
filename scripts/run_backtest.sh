#!/usr/bin/env bash
set -euo pipefail
python -m backtest.engine --industry robotics --strategies ORB,VWAP --initial-cash 100000