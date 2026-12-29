#!/bin/sh
# waits (under 3 minutes) for a line in a log
for i in $(seq 1 80); do grep -q "$2" "$1" && break; sleep 2; done; grep -E "Error|FAIL|error|draws|BAKE living|ROUND" "$1" | tail -20
