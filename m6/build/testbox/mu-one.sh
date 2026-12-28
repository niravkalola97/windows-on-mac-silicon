#!/bin/sh
# Runs one firmware test file and prints one result line. Usage: mu-one.sh <module> <logdir>
if python -m unittest "$1" > "$2/$1.log" 2>&1; then r=ok; else r=FAIL; fi
echo "$r $1 | $(grep -E '^Ran' "$2/$1.log") | $(tail -1 "$2/$1.log")"
