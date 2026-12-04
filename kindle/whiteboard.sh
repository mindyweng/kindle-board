#!/bin/sh
# Name: Whiteboard
# Author: Mindy

# Family whiteboard for Kindle Paperwhite (jailbroken).
# - 05:00 daily: wakes, turns Wi-Fi on, downloads today's images from GitHub,
#   turns Wi-Fi off, shows today's question, goes back to sleep.
# - Power button: wakes and flips question <-> answer.
# - If the download fails, it uses whatever images are already in /mnt/us/board.
# - Updates itself from GitHub during the daily sync.
# - To exit: hold the power button ~15s to restart the Kindle.
BASE_URL="https://raw.githubusercontent.com/mindyweng/kindle-board/images/board"
FBINK=/mnt/us/libkh/bin/fbink
DIR=/mnt/us/board
LOG=$DIR/log.txt
WAKE_H=5; WAKE_M=0

log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG"; }

trim_log() {
  [ -f "$LOG" ] && [ $(wc -l < "$LOG") -gt 500 ] && { tail -200 "$LOG" > "$LOG.tmp"; mv "$LOG.tmp" "$LOG"; }
}

show() {
  f="$DIR/$DAY-$SLOT.png"; [ -f "$f" ] || f="$DIR/default.png"
  $FBINK -q -c -f -g file="$f" >> "$LOG" 2>&1
  log "show $f"
}

wifi_on() {
  lipc-set-prop com.lab126.cmd wirelessEnable 1 >> "$LOG" 2>&1
  i=0
  while [ $i -lt 45 ]; do
    st=$(lipc-get-prop com.lab126.wifid cmState 2>/dev/null)
    [ "$st" = "CONNECTED" ] && { sleep 3; return 0; }
    sleep 2; i=$((i+1))
  done
  log "wifi: not connected (state=$st)"; return 1
}

wifi_off() { lipc-set-prop com.lab126.cmd wirelessEnable 0 >> "$LOG" 2>&1; }

# Download today's (and tomorrow's) images. Keeps old files if anything fails.
sync_images() {
  wifi_on || { wifi_off; return 1; }
  ok=0
  tomorrow=$(date -d @$(( $(date +%s) + 86400 )) +%Y-%m-%d 2>/dev/null)
  for d in $DAY $tomorrow; do
    for s in am pm; do
      if curl -fsS --max-time 60 -o "$DIR/.dl.png" "$BASE_URL/$d-$s.png" 2>> "$LOG"; then
        mv "$DIR/.dl.png" "$DIR/$d-$s.png"; ok=$((ok+1))
      fi
    done
  done
  rm -f "$DIR/.dl.png"
  self_update
  wifi_off
  log "sync: downloaded $ok files"
  if [ "$UPDATED" = 1 ]; then log "restarting with new script"; exec /bin/sh "$SELF"; fi
  # keep only the last ~10 days of images
  find "$DIR" -name '20??-??-??-*.png' -mtime +10 -exec rm -f {} \; 2>/dev/null
}

secs_to_wake() {
  now=$(( $(date +%H | sed 's/^0//')*3600 + $(date +%M | sed 's/^0//')*60 + $(date +%S | sed 's/^0//') ))
  s=$(( WAKE_H*3600 + WAKE_M*60 - now ))
  [ $s -le 30 ] && s=$(( s + 86400 ))
  echo $s
}

find_rtc() {
  for r in /sys/class/rtc/rtc1 /sys/class/rtc/rtc0; do
    [ -w "$r/wakealarm" ] && { echo $r; return; }
  done
}

# Sleep until $1 (epoch seconds). Returns early if the power button wakes us.
# If the Kindle refuses to suspend, retry instead of giving up for the day.
sleep_until() {
  target=$1; RTC=$(find_rtc); fails=0
  while [ $(date +%s) -lt $(( target - 5 )) ]; do
    if [ -z "$RTC" ]; then log "no writable rtc, waiting awake"; sleep 60; continue; fi
    echo 0 > $RTC/wakealarm
    echo $(( $(cat $RTC/since_epoch) + target - $(date +%s) )) > $RTC/wakealarm
    sync; sleep 1
    t0=$(date +%s)
    echo mem > /sys/power/state 2>> "$LOG"
    t1=$(date +%s)
    [ $(( t1 - t0 )) -ge 4 ] && return     # we really slept: alarm or button woke us
    fails=$((fails+1)); [ $fails -le 3 ] || [ $((fails % 20)) -eq 0 ] && log "suspend failed ($fails), retrying"
    sleep 5
  done
}

# Self-update: if the script in the repo changed, swap it in and restart.
SELF=/mnt/us/documents/whiteboard.sh
SCRIPT_URL="https://raw.githubusercontent.com/mindyweng/kindle-board/main/kindle/whiteboard.sh"
self_update() {
  curl -fsS --max-time 60 -o "$DIR/.new.sh" "$SCRIPT_URL" 2>> "$LOG" || return
  if sh -n "$DIR/.new.sh" 2>/dev/null && grep -q "^# Name: Whiteboard" "$DIR/.new.sh" && ! cmp -s "$DIR/.new.sh" "$SELF"; then
    cp "$DIR/.new.sh" "$SELF"; UPDATED=1; log "self-update: new script installed"
  fi
  rm -f "$DIR/.new.sh"
}

run() {
  log "=== whiteboard start"
  sleep 3
  stop lab126_gui >> "$LOG" 2>&1 || stop framework >> "$LOG" 2>&1
  lipc-set-prop com.lab126.powerd preventScreenSaver 1 >> "$LOG" 2>&1
  sleep 3
  DAY=$(date +%Y-%m-%d); SLOT=am
  sync_images
  while true; do
    show
    trim_log
    sleep 1
    target=$(( $(date +%s) + $(secs_to_wake) ))
    sleep_until $target
    if [ $(date +%s) -ge $(( target - 60 )) ]; then
      DAY=$(date +%Y-%m-%d); SLOT=am; log "wake: new day"
      sync_images
    else
      [ "$SLOT" = am ] && SLOT=pm || SLOT=am; log "wake: button -> $SLOT"
    fi
  done
}

run > /dev/null 2>&1 &
