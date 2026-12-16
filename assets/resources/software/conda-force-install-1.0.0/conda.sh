#!/usr/bin/env bash
# Conda安装计划 → 下载候选URL → 归档校验 → 指定环境本地安装。
wb_conda_plan_urls() (
  (($#==2)) || { printf 'Usage: wb_conda_plan_urls PLAN OUTPUT_TSV\n' >&2; return 2; }
  local plan=$1 output=$2 temp line display spec rest location dist channel platform remaining name version build url1 url2 count=0 number=0
  [[ -f $plan && ! -e $output && -d $(dirname -- "$output") ]] || { printf 'Expected input file, new output filename and existing output parent\n' >&2; return 2; }
  temp=$(mktemp "${output}.part.XXXXXX") || return; trap 'rm -f -- "$temp"' EXIT
  printf 'package\tversion\tbuild\tchannel\tplatform\tconda_url\ttar_bz2_url\n' > "$temp"
  while IFS= read -r line || [[ -n $line ]]; do
    ((number+=1)); line=${line%$'\r'}; [[ $line =~ ^[[:space:]]*($|#) ]] && continue
    read -r display spec rest <<< "$line"
    [[ $spec == *::* && -z $rest ]] || { printf 'Invalid plan line %s: expected NAME CHANNEL/PLATFORM::NAME-VERSION-BUILD\n' "$number" >&2; return 2; }
    location=${spec%%::*}; dist=${spec#*::}; dist=${dist%.tar.bz2}; dist=${dist%.conda}
    channel=${location%/*}; platform=${location##*/}; build=${dist##*-}; remaining=${dist%-*}; version=${remaining##*-}; name=${remaining%-*}
    [[ $platform =~ ^(linux-64|linux-aarch64|linux-ppc64le|osx-64|osx-arm64|win-64|noarch)$ && $name =~ ^[A-Za-z0-9_.-]+$ && $version =~ ^[A-Za-z0-9_.+!]+$ && $build =~ ^[A-Za-z0-9_.]+$ && $dist == "$name-$version-$build" ]] || { printf 'Invalid package spec at line %s\n' "$number" >&2; return 2; }
    if [[ $channel =~ ^pkgs/(main|r|msys2)$ ]]; then
      url1="https://repo.anaconda.com/$channel/$platform/$dist.conda"; url2="https://repo.anaconda.com/$channel/$platform/$dist.tar.bz2"
    elif [[ $channel =~ ^[A-Za-z0-9_.-]+$ && $channel != defaults ]]; then
      url1="https://anaconda.org/$channel/$name/$version/download/$platform/$dist.conda"; url2="https://anaconda.org/$channel/$name/$version/download/$platform/$dist.tar.bz2"
    else printf 'Unsupported channel at line %s; preserve the actual pkgs/main, pkgs/r or named channel\n' "$number" >&2; return 2; fi
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$version" "$build" "$channel" "$platform" "$url1" "$url2" >> "$temp"; ((count+=1))
  done < "$plan"
  ((count)) || { printf 'Plan contains no packages\n' >&2; return 2; }
  ln -- "$temp" "$output" || return; printf 'Prepared %s packages: %s\n' "$count" "$output"
)

_wb_conda_archive_ok() {
  local file=$1 kind=${2:-$1} members
  [[ -f $file && -s $file ]] || return 1
  case $kind in
    *.conda) unzip -tqq "$file" >/dev/null 2>&1 || return 1; members=$(unzip -Z1 "$file") || return
      grep -Eq '^metadata.json$' <<< "$members" && grep -Eq '^info-.+\.tar\.zst$' <<< "$members" && grep -Eq '^pkg-.+\.tar\.zst$' <<< "$members";;
    *.tar.bz2) members=$(tar -tjf "$file" 2>/dev/null) || return 1; grep -Eq '^(\./)?info/index.json$' <<< "$members";;
    *) return 1;;
  esac
}

wb_conda_download_plan() (
  local execute=0; if [[ ${1:-} == --execute ]]; then execute=1; shift; fi
  (($#>=2 && $#<=3)) || { printf 'Usage: wb_conda_download_plan [--execute] URLS_TSV DIRECTORY [TRIES=3]\n' >&2; return 2; }
  local manifest=$1 directory=$2 tries=${3:-3} header name version build channel platform url1 url2 url filename target partial ok failed=0 total=0 fail_log
  [[ -f $manifest ]] && wb_positive "$tries" || return 2
  IFS= read -r header < "$manifest"; [[ $header == $'package\tversion\tbuild\tchannel\tplatform\tconda_url\ttar_bz2_url' ]] || { printf 'Unexpected manifest header\n' >&2; return 2; }
  if ((execute)); then
    command -v wget >/dev/null && command -v unzip >/dev/null && command -v tar >/dev/null || { printf 'Requires wget, unzip and tar\n' >&2; return 2; }
    mkdir -p -- "$directory" || return; fail_log="$directory/failed_downloads.$$.tsv"; printf 'package\tconda_url\ttar_bz2_url\n' > "$fail_log"
  fi
  while IFS=$'\t' read -r name version build channel platform url1 url2 || [[ -n $name ]]; do
    [[ $name == package && $version == version ]] && continue; [[ -z $name ]] && continue; ((total+=1))
    [[ $name =~ ^[A-Za-z0-9_.-]+$ && $version =~ ^[A-Za-z0-9_.+!]+$ && $build =~ ^[A-Za-z0-9_.]+$ ]] || { printf 'Invalid manifest package row\n' >&2; return 2; }
    ok=0
    for url in "$url1" "$url2"; do
      filename=${url##*/}; [[ $url == https://* && ( $filename == "$name-$version-$build.conda" || $filename == "$name-$version-$build.tar.bz2" ) ]] || { printf 'Invalid candidate URL for %s\n' "$name" >&2; return 2; }
      target="$directory/$filename"; partial="$target.part"
      if ((!execute)); then printf 'Candidate: '; wb_run --dry-run -- wget --continue --tries="$tries" --timeout=30 -O "$partial" "$url"; continue; fi
      if _wb_conda_archive_ok "$target"; then printf 'REUSE %s\n' "$target"; ok=1; break; fi
      if [[ -e $target ]]; then mv -- "$target" "$target.invalid.$$" || return; fi
      if wget --continue --tries="$tries" --timeout=30 -O "$partial" "$url" && _wb_conda_archive_ok "$partial" "$filename"; then
        if [[ -e $target ]]; then mv -- "$target" "$target.invalid.$$" || return; fi
        mv -- "$partial" "$target" || return; printf 'DOWNLOADED %s\n' "$target"; ok=1; break
      fi
      printf 'Candidate failed or is not a valid package: %s\n' "$url" >&2
    done
    if ((execute && !ok)); then ((failed+=1)); printf '%s\t%s\t%s\n' "$name" "$url1" "$url2" >> "$fail_log"; fi
  done < "$manifest"
  ((total)) || { printf 'Manifest contains no package rows\n' >&2; return 2; }
  if ((execute)); then printf 'Packages: %s; failed: %s; report: %s\n' "$total" "$failed" "$fail_log"; fi
  ((failed==0))
)

wb_conda_verify_archives() (
  (($#==2)) || { printf 'Usage: wb_conda_verify_archives DIRECTORY OUTPUT_SHA256\n' >&2; return 2; }
  local directory output=$2 temp file name count=0; directory=$(cd -- "$1" && pwd -P) || return
  [[ ! -e $output && -d $(dirname -- "$output") ]] || { printf 'Use a new output filename with an existing parent\n' >&2; return 2; }
  command -v unzip >/dev/null && command -v tar >/dev/null || return 2
  temp=$(mktemp "${output}.part.XXXXXX") || return; trap 'rm -f -- "$temp"' EXIT; shopt -s nullglob
  for file in "$directory"/*.conda "$directory"/*.tar.bz2; do
    _wb_conda_archive_ok "$file" || { printf 'Invalid package archive: %s\n' "$file" >&2; return 1; }
    name=${file##*/}; (cd -- "$directory" && sha256sum -- "$name") >> "$temp" || return; ((count+=1))
  done
  ((count)) || { printf 'No package archives found\n' >&2; return 2; }
  ln -- "$temp" "$output" || return; printf 'Verified %s package archives: %s\n' "$count" "$output"
)

wb_conda_install_local() (
  local execute=0; if [[ ${1:-} == --execute ]]; then execute=1; shift; fi
  (($#==2)) || { printf 'Usage: wb_conda_install_local [--execute] ENV DIRECTORY\n' >&2; return 2; }
  local environment=$1 directory file stem remaining name old failed=0 count=0
  [[ $environment =~ ^[A-Za-z0-9_.-]+$ && $environment != base ]] || { printf 'Use a named analysis environment other than base\n' >&2; return 2; }
  directory=$(cd -- "$2" && pwd -P) || return; shopt -s nullglob
  local -a files=() r_files=() py_files=() others=(); local -A chosen=() versions=()
  for file in "$directory"/*.conda "$directory"/*.tar.bz2; do
    stem=${file##*/}; stem=${stem%.tar.bz2}; stem=${stem%.conda}; [[ $stem =~ ^[A-Za-z0-9_.+!-]+$ && $stem == *-*-* ]] || { printf 'Invalid package filename: %s\n' "$file" >&2; return 2; }
    [[ -z ${chosen[$stem]+yes} ]] || continue; chosen[$stem]=$file
    remaining=${stem%-*}; name=${remaining%-*}; old=${versions[$name]:-}; [[ -z $old || $old == "$stem" ]] || { printf 'Multiple versions/builds for %s; use one coherent package plan per directory\n' "$name" >&2; return 2; }; versions[$name]=$stem
    case $name in r-base) r_files+=("$file");; python) py_files+=("$file");; *) others+=("$file");; esac
  done
  files=("${r_files[@]}" "${py_files[@]}" "${others[@]}"); ((${#files[@]})) || { printf 'No package archives found\n' >&2; return 2; }
  if ((execute)); then
    command -v unzip >/dev/null && command -v tar >/dev/null || return 2
    for file in "${files[@]}"; do _wb_conda_archive_ok "$file" || { printf 'Invalid package archive: %s\n' "$file" >&2; return 1; }; done
    conda list --name "$environment" >/dev/null || return
  fi
  for file in "${files[@]}"; do
    if ((execute)); then conda install --offline --use-local --yes --name "$environment" "$file" || { ((failed+=1)); printf 'INSTALL_FAILED %s\n' "$file" >&2; }
    else wb_run --dry-run -- conda install --offline --use-local --yes --name "$environment" "$file"; fi
    ((count+=1))
  done
  printf 'Packages: %s; failed installations: %s\n' "$count" "$failed"; ((failed==0))
)
