# Home Assistant Tool Info integration

A small custom Home Assistant integration that exposes configured tool information as sensors.

- The integration creates **one Home Assistant device per tool**.
- Each key under a tool's `sensors` object becomes a sensor attached to that tool device.
- HACS-compatible custom repository layout.
- No external Python dependencies.

## HACS install

1. Push this repo to GitHub.
2. In Home Assistant, open **HACS → Integrations → ⋮ → Custom repositories**.
3. Add the GitHub repo URL.
4. Select category **Integration**.
5. Install **Tool Info**.
6. Restart Home Assistant.
7. Add it from **Settings → Devices & services → Add integration → Tool Info**.

## Manual install

Copy the integration into Home Assistant:

```bash
mkdir -p /config/custom_components
cp -r custom_components/tool_info /config/custom_components/tool_info
```

Restart Home Assistant, then add it from:

**Settings → Devices & services → Add integration → Tool Info**

## Example tools JSON

Paste this into the config flow:

```json
[
  {
    "id": "trademe",
    "name": "Trade Me",
    "manufacturer": "Trade Me",
    "model": "Marketplace API",
    "sw_version": "v1",
    "sensors": {
      "status": "connected",
      "last_poll": "unknown",
      "sold_items_waiting": 0
    }
  },
  {
    "id": "printify",
    "name": "Printify",
    "manufacturer": "Printify",
    "model": "Orders API",
    "sensors": {
      "status": "connected",
      "shop": "JwsoatLimited",
      "orders_today": 0
    }
  },
  {
    "id": "digital_email",
    "name": "Digital Email Sender",
    "manufacturer": "Google Workspace",
    "model": "SMTP",
    "sensors": {
      "status": "ready",
      "last_sent": "unknown",
      "failed_sends": 0
    }
  }
]
```

## Result

Home Assistant will show three devices inside the **Tool Info** integration:

- Trade Me
- Printify
- Digital Email Sender

Each device will have its own sensors, for example:

- `sensor.trade_me_status`
- `sensor.trade_me_sold_items_waiting`
- `sensor.printify_orders_today`
- `sensor.digital_email_sender_failed_sends`

## Release/update workflow for HACS

After changes:

```bash
git add .
git commit -m "Describe the change"
git tag v0.1.1
git push origin main --tags
```

HACS can update from the GitHub repository. Tags make versions clearer for users.

## Notes

This first version is static/config-driven. To make the sensors update live, wire `sensor.py` to your API scripts or a local JSON status file and call `async_write_ha_state()` after each update.
