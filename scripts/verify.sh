#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

sh -n skills/wayfinder/plan-init.sh
sh -n skills/wayfinder/publish-map.sh
python3 -B -m unittest skills/{wayfinder,wayfinder-runner,wayfinder-master,council-audit/scripts}/test_*.py
