# TV Remote · multi-driver

Minimal, single-file web remote for LAN-controllable Smart TVs. No build step,
no dependencies — open `index.html` in a browser on the same Wi-Fi as the TV.

A driver layer maps one logical button set to each brand's protocol. What a
plain local HTML file can reliably reach (plain HTTP, no pairing/cert):

| Brand | Protocol / port | Support |
|---|---|---|
| **Philips** | JointSpace `:1925` | ✅ full — status, volume slider, all keys |
| **Roku / TCL-Roku** | ECP `:8060` | ✅ commands (fire-and-forget; responses unreadable in-browser due to no CORS) |
| **Samsung / LG / Sony** | WebSocket/REST w/ token·pairing·TLS | ⛔ not from a local file — the browser can't negotiate their auth; use the official app |

**Discover** auto-detects Philips (confirmed by reading `/system`) or Roku
(port `:8060` open) on your subnet and selects the right driver.

![status: single-file](https://img.shields.io/badge/single--file-HTML-38e1b0) ![deps: none](https://img.shields.io/badge/deps-none-2bb3ff)

## Features

- **Live status** (polled every 4 s): model, current activity, volume, Ambilight mode, connection indicator.
- **Volume** slider + mute, synced to the TV's real volume.
- **D-pad** navigation (▲▼◀▶ / OK), Back, Home, Options.
- **Playback**: rewind / play-pause / stop / fast-forward.
- **Channel / Source / Standby** (Standby asks for confirmation).
- **Numeric keypad** 0–9.
- **Discover TV**: scans the local `/24` for a responding JointSpace device and fills in its IP.
- **Console** showing each command sent and any network error.

## Usage

1. Open `index.html` in your browser (double-click, or `open index.html`).
2. It defaults to `192.168.18.10`. If your TV is elsewhere, click **Descubrir TV** or type the IP.
3. Control away.

Commands are sent as "simple" `POST text/plain` requests to avoid a CORS
preflight the TV rejects; reads are plain `GET`s. The API already returns
`Access-Control-Allow-Origin: *`.

### Where it works

The TV only speaks plain HTTP on the LAN, so an **HTTPS** page (GitHub Pages)
needs the browser to allow HTTPS → `http://<private-ip>`:

| Page served from | Android / desktop Chrome, Edge | iPhone / iPad (any browser) | Firefox |
|---|---|---|---|
| `https://` (GitHub Pages) | ✅ after granting *Local network access* | ⛔ blocked | ⛔ blocked |
| `http://` on your LAN, or `file://` | ✅ | ✅ | ✅ |

Chrome implements [Local Network Access](https://developer.chrome.com/blog/local-network-access),
so the page asks for the permission and the request goes through. On iOS every
browser (Safari, Chrome, Firefox, Edge…) is WebKit, which has no such
permission and blocks the request as mixed content **before it leaves the
phone**. The iOS *Settings → Privacy → Local Network* toggle does not change
this: it governs native apps, not mixed content inside a web page. No change
to this page can work around it while it is served over HTTPS.

### iPhone / iPad

Load the remote from an `http://` address instead:

1. On any computer on the same Wi-Fi, in this folder:
   `python3 -m http.server 8000`
2. On the iPhone open `http://<computer-ip>:8000/` and, optionally,
   *Share → Add to Home Screen*.

Any always-on LAN device (Raspberry Pi, NAS, router with a web server) can
host `index.html` the same way, so the computer doesn't need to stay on.

Or skip the browser entirely: the iOS **Shortcuts** app is a native app and can
call the TV over HTTP. Step-by-step guide (Spanish):
[docs/ios-atajos.md](docs/ios-atajos.md).

## API reference

Built against JointSpace API v6 (`http://<tv-ip>:1925/6/...`):

| Action | Request |
|---|---|
| Model / system info | `GET /6/system` |
| Volume read | `GET /6/audio/volume` |
| Volume set | `POST /6/audio/volume` `{"muted":false,"current":N}` |
| Remote key | `POST /6/input/key` `{"key":"Standby"}` |
| Current context | `GET /6/context` |
| Ambilight mode | `GET /6/ambilight/mode` |

Common keys: `Standby`, `VolumeUp`, `VolumeDown`, `Mute`, `CursorUp/Down/Left/Right`,
`Confirm`, `Back`, `Home`, `Options`, `ChannelStepUp/Down`, `Source`, `WatchTV`,
`PlayPause`, `Stop`, `FastForward`, `Rewind`, `Digit0`–`Digit9`.

## Notes

The default IP is a non-routable private address (RFC 1918) and exposes nothing.
No credentials or device identifiers are stored in this project.

## License

MIT
