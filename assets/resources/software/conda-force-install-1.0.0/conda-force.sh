#!/usr/bin/env bash
# 独立入口，与whispersbio-bash 0.3.0使用同一套函数实现。
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P) || exit
source "$script_dir/common.sh"
source "$script_dir/conda.sh"
command=${1:-help}; (($#==0)) || shift
case $command in
  plan) wb_conda_plan_urls "$@";;
  download) wb_conda_download_plan "$@";;
  verify) wb_conda_verify_archives "$@";;
  install) wb_conda_install_local "$@";;
  version) printf '%s\n' '1.0.0';;
  help|-h|--help) printf '%s\n' 'Conda force-download workflow 1.0.0' 'Commands: plan, download, verify, install, version' 'Download/install print commands by default; add --execute after the subcommand to run.';;
  *) printf 'Unknown command: %s\n' "$command" >&2; exit 2;;
esac
