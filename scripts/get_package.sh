#!/bin/bash
# Usage: get_package NAME PATH   Downloads an Apache release to /opt/NAME.
set -euo pipefail
name=$1; path=$2; file=$(basename "$path")
base=${APACHE_BASE:-https://archive.apache.org/dist}
case "$file" in
  hadoop-2.10.2.tar.gz)
    want=c61038cf1a8844636121e06724ef5d2ca7ff831fc1abeb88cb2670b0869f132a ;;
  apache-hive-2.3.9-bin.tar.gz)
    want=1996327c96672e7ea8eaa8fc63972c75bc095287a32612e545e0e51c1622cb5c ;;
  pig-0.17.0.tar.gz)
    want=6d613768e9a6435ae8fa758f8eef4bd4f9d7f336a209bba3cd89b843387897f3 ;;
  hbase-1.7.2-bin.tar.gz)
    want=e964943270c4755db2531e38a79e681ba45609a5db8d9e8c32a71b0cdbd5a228 ;;
  sqoop-1.4.7.bin__hadoop-2.6.0.tar.gz)
    want=64111b136dbadcb873ce17e09201f723d4aea81e5e7c843e400eb817bb26f235 ;;
  *) echo "No checksum is listed for $file"; exit 1 ;;
esac
cd /tmp
for try in 1 2 3 4 5; do
  curl -fL --retry 5 --retry-delay 5 -C - -sS -o "$file" "$base/$path" && break
  echo "Download attempt $try stopped. Trying again."; sleep 5
done
echo "$want  $file" | sha256sum -c -
mkdir -p "/opt/$name"
tar -xzf "$file" -C "/opt/$name" --strip-components=1
rm -f "$file"
rm -rf "/opt/$name/docs" "/opt/$name/share/doc" "/opt/$name/src" "/opt/$name/test"
