#!/usr/bin/env bash
cd "/Users/earq/Projects/ glasses-seller" || exit 1

OUTPUT=$(bash scripts/verify.sh 2>&1)
EXIT=$?

if [ "$EXIT" -ne 0 ]; then
  jq -n --arg reason "scripts/verify.sh failed (exit $EXIT):
$OUTPUT" '{decision: "block", reason: $reason}'
fi
