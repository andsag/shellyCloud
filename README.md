# shellyCloud

Control your Shelly relay device through Shelly Cloud from Home Assistant.
Works with Gen1 devices (e.g. Shelly 1) and Gen2+/Gen3 devices (e.g. Shelly 1 Mini Gen3).

1. Copy `shellyOne.py` to the `<config>/python_scripts/` folder.
2. Copy `shelly.ini.example` to `<config>/python_scripts/shelly.ini` and fill in `server`, `id` and `auth_key`.
   Restrict access to it, e.g. `chmod 600 shelly.ini`, and never commit it.
3. Copy the content of `configuration.yaml` to your configuration file and restart Home Assistant.

## Why a config file

Home Assistant logs the full command line when a `command_line` command fails,
so an `auth_key` passed as an argument ends up in the logs. The key grants access
to every device on the Shelly account. Keeping it in `shelly.ini` also means it is
written once instead of three times.

## Where to find the values

- `auth_key` and `server`: Shelly app, *Settings → Home settings → Cloud → Key*
  (Authorization cloud key). Changing the account password generates a new key;
  the old one stops working.
- `server` must be the server of the account the device is registered to.
  For a device shared with you, your own key worked together with the owner's
  server (the one shown in your app can differ). This is an observation, not
  documented by Shelly.

## Troubleshooting

The script exits with code 1 and writes the reason to stderr, but Home Assistant
only logs `Command failed (with return code 1)`. Set `log_file` in `shelly.ini`
to see the reason (the auth key is masked). For example
`errors={'device_not_found': ...}` usually means a wrong `id` or `server`.
