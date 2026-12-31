#!/usr/bin/env bash
# Runs the installed apps on a separate, invisible COSMIC desktop, for screenshots.
#
#   ./screenshots.sh up                 start the desktop and the invented mail and web pages
#   ./screenshots.sh mail               start KosmicMail on it
#   ./screenshots.sh workspace          start KosmicWorkspace on it
#   ./screenshots.sh do ARGS...         click and type: arguments for xdotool, in 3840x2400 pixels
#   ./screenshots.sh shot NAME          save what's on it as work/raw/NAME.png
#   ./screenshots.sh down               stop everything
#
# Needs weston, xwayland and xdotool. Everything is kept in ./work, with its own settings, D-Bus
# and keyring, so your real accounts, apps and desktop are never read, changed or shown.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
work="$here/work"
home="$work/home"
# Sockets have a short length limit, so this can't be in ./work.
run="${XDG_RUNTIME_DIR:-/tmp}/kosmic-shots"
mkdir -p "$work/raw" "$work/log"

# Runs a command on the nested desktop.
inside() {
    env -u DISPLAY -u XDG_ACTIVATION_TOKEN -u COSMIC_SESSION_SOCK XDG_RUNTIME_DIR="$run" WAYLAND_DISPLAY=wayland-1 \
        DBUS_SESSION_BUS_ADDRESS="$(cat "$run/bus")" XDG_CURRENT_DESKTOP=COSMIC XDG_SESSION_TYPE=wayland \
        XDG_CONFIG_HOME="$home/config" XDG_DATA_HOME="$home/data" XDG_STATE_HOME="$home/state" XDG_CACHE_HOME="$home/cache" "$@"
}

until_ok() {
    for _ in $(seq 75); do "$@" >/dev/null 2>&1 && return; sleep .2; done
    echo "Timed out waiting for: $*. See $work/log." >&2
    exit 1
}

# Starts a program in the background as a systemd unit, so `down` stops exactly that.
unit() {
    local name="$1"; shift
    systemd-run --user --quiet --collect --unit="kosmic-shots-$name" --property=StandardOutput="truncate:$work/log/$name.log" \
        --property=StandardError="truncate:$work/log/$name.log" --setenv=PATH="$PATH" \
        --setenv=LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" --setenv=WESTON_MODULE_MAP="${WESTON_MODULE_MAP:-}" "$@"
}

certificate() {
    [[ -f "$work/localhost.pem" ]] && return
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=KosmicMail screenshots CA" \
        -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" \
        -keyout "$work/ca-key.pem" -out "$work/ca.pem" 2>/dev/null
    openssl req -newkey rsa:2048 -nodes -subj "/CN=localhost" \
        -keyout "$work/localhost-key.pem" -out "$work/localhost.csr" 2>/dev/null
    printf 'subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nauthorityKeyIdentifier=keyid\nsubjectKeyIdentifier=hash\n' > "$work/ext.cnf"
    openssl x509 -req -in "$work/localhost.csr" -CA "$work/ca.pem" -CAkey "$work/ca-key.pem" \
        -CAcreateserial -days 3650 -extfile "$work/ext.cnf" -out "$work/localhost.pem" 2>/dev/null
    # The app trusts this CA only when launched by this script, through SSL_CERT_FILE.
    cat /etc/ssl/certs/ca-certificates.crt "$work/ca.pem" > "$work/ca-bundle.pem"
}

settings() {
    mkdir -p "$home"/{config/cosmic,data,state,cache}
    local cosmic="$home/config/cosmic" dir
    # Your theme, but no other settings.
    for dir in "${XDG_CONFIG_HOME:-$HOME/.config}"/cosmic/com.system76.CosmicTheme.{Dark,Light,Mode}*; do
        [[ -e "$dir" && ! -e "$cosmic/$(basename "$dir")" ]] && cp -r "$dir" "$cosmic/"
    done
    [[ -f "$work/wallpaper.png" ]] || python3 -I "$here/wallpaper.py" "$work/wallpaper.png"
    mkdir -p "$cosmic/com.system76.CosmicBackground/v1"
    echo true > "$cosmic/com.system76.CosmicBackground/v1/same-on-all"
    echo "(output: \"all\", source: Path(\"$work/wallpaper.png\"), filter_by_theme: false, rotation_frequency: 300, transition_duration: 0, filter_method: Lanczos, scaling_mode: Zoom, sampling_method: Alphanumeric)" \
        > "$cosmic/com.system76.CosmicBackground/v1/all"
    mkdir -p "$cosmic/com.kosmicapps.Workspace/v1"
    [[ -f "$cosmic/com.kosmicapps.Workspace/v1/profiles" ]] || cp "$here/profiles.ron" "$cosmic/com.kosmicapps.Workspace/v1/profiles"
}

case "${1:-}" in
up)
    certificate
    settings
    mkdir -p "$run" && chmod 700 "$run"
    unit imap python3 -I -u "$here/imap_server.py" --cert "$work/localhost.pem" --key "$work/localhost-key.pem"
    unit pages python3 -I -u "$here/pages_server.py" --cert "$work/localhost.pem" --key "$work/localhost-key.pem"
    # An invisible screen, with an X server on it that takes made-up mouse and keyboard input.
    unit weston env -u DISPLAY -u WAYLAND_DISPLAY XDG_RUNTIME_DIR="$run" weston --backend=headless-backend.so --renderer=gl \
        --width=3840 --height=2400 --shell=kiosk-shell.so --socket=outer --idle-time=0 --no-config --debug
    until_ok test -S "$run/outer"
    unit x env -u DISPLAY XDG_RUNTIME_DIR="$run" WAYLAND_DISPLAY=outer Xwayland :77 -geometry 3840x2400 -noreset
    until_ok test -S /tmp/.X11-unix/X77
    # COSMIC's compositor on that, with its own D-Bus and a throwaway keyring.
    # shellcheck disable=SC2016
    unit desktop env -u WAYLAND_DISPLAY -u XDG_ACTIVATION_TOKEN -u COSMIC_SESSION_SOCK DISPLAY=:77 XDG_RUNTIME_DIR="$run" \
        XDG_CONFIG_HOME="$home/config" XDG_DATA_HOME="$home/data" XDG_STATE_HOME="$home/state" XDG_CACHE_HOME="$home/cache" \
        XDG_CURRENT_DESKTOP=COSMIC XDG_SESSION_TYPE=wayland COSMIC_BACKEND=winit COSMIC_DISABLE_XWAYLAND=1 \
        dbus-run-session -- bash -c '
            echo "$DBUS_SESSION_BUS_ADDRESS" > "$XDG_RUNTIME_DIR/bus"
            WAYLAND_DISPLAY=wayland-1 DISPLAY= dbus-update-activation-environment --all
            echo -n screenshots | gnome-keyring-daemon --unlock --components=secrets
            exec cosmic-comp'
    until_ok test -S "$run/wayland-1"
    until_ok env DISPLAY=:77 xdotool search --name . windowmove 0 0 windowsize 3840 2400 windowfocus
    until_ok inside cosmic-randr mode WINIT-0 3840 2400 --scale 2
    inside setsid cosmic-bg > "$work/log/bg.log" 2>&1 &
    # The portal that D-Bus starts misses the keyring, so replace it with one that sees it.
    inside setsid /usr/libexec/xdg-desktop-portal -r > "$work/log/portal.log" 2>&1 &
    until_ok inside busctl --user introspect org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop org.freedesktop.portal.Secret
    echo "Ready."
    ;;
mail)
    # In an app scope, which is how the Secret portal knows which app is asking.
    systemd-run --user --scope --quiet --collect --unit="app-com.kosmicapps.Mail-shots$$.scope" \
        bash -c "$(declare -f inside); run='$run' home='$home'; inside env SSL_CERT_FILE='$work/ca-bundle.pem' kosmicmail" > "$work/log/mail.log" 2>&1 &
    ;;
workspace)
    # The proxy answers for every web address, so no real service is contacted.
    inside env KOSMIC_WORKSPACE_CEF_FLAGS="proxy-server=http://127.0.0.1:1443 ignore-certificate-errors use-fake-device-for-media-stream" \
        kosmic-workspace > "$work/log/workspace.log" 2>&1 &
    ;;
do)
    DISPLAY=:77 xdotool "${@:2}"
    ;;
shot)
    folder="$(mktemp -d)"
    (cd "$folder" && XDG_RUNTIME_DIR="$run" WAYLAND_DISPLAY=outer weston-screenshooter)
    mv "$folder"/*.png "$work/raw/$2.png"
    rmdir "$folder"
    ;;
down)
    systemctl --user stop 'app-com.kosmicapps.Mail-shots*.scope' 'kosmic-shots-*.service' 2>/dev/null || true
    ;;
*)
    sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
    ;;
esac
