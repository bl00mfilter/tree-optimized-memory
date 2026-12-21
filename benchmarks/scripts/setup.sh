#!/bin/bash
set -eu
mkdir -p benchmarks/{after,before,comparison,graphs} results/{raw,graphs}
{
  cat /etc/os-release
  uname -srmo
  head -8 /proc/cpuinfo
  nproc
  free -h
  df -Ti /dev/shm /tmp
  gcc --version
  ldd --version
  make --version
  python3 -V
  python3 -c 'import numpy,pandas,matplotlib,scipy;print(numpy.__version__,pandas.__version__,matplotlib.__version__,scipy.__version__)'
  valgrind --version
  git --version
  echo "LC_ALL=C TZ=UTC seed=731 WORKERS=${WORKERS:-6}"
} > benchmarks/environment.txt
