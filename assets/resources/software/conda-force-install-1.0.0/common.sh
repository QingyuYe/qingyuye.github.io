#!/usr/bin/env bash
# 与Bash包相同的参数检查和命令预览辅助函数。
wb_positive() { [[ ${1:-} =~ ^[1-9][0-9]*$ ]] || { printf 'Expected positive integer: %s\n' "${1:-}" >&2; return 2; }; }
wb_run() {
  local execute=0
  case ${1:-} in --execute) execute=1; shift;; --dry-run) shift;; esac
  [[ ${1:-} != -- ]] || shift
  (($#)) || { printf 'Missing command\n' >&2; return 2; }
  if ((execute)); then "$@"; else printf '%q ' "$@"; printf '\n'; fi
}
