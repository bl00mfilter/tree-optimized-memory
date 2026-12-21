#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
make benchmark-all
