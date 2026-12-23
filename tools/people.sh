#!/bin/sh
# usage: people.sh <rocketbox/Assets> <human-atlas/public/models>
~/bl/bin/python "$(dirname "$0")/gen_people.py" "$1" "$2" "$(dirname "$0")/../web/a"
