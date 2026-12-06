import json
import shutil
import subprocess


def run(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=8
        )
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def inspect():
    data = {
        "root": "uid=0" in run(["su", "-c", "id"]),
        "wifi": {},
        "interface": "wlan0",
        "interfaces": [],
        "addresses": "",
        "routes": [],
        "dns_properties": []
    }

    wifi_command = shutil.which("termux-wifi-connectioninfo")

    if wifi_command:
        output = run([wifi_command])
        try:
            data["wifi"] = json.loads(output)
        except json.JSONDecodeError:
            data["wifi"] = {"error": "Resposta Wi-Fi inválida"}

    data["interfaces"] = run(
        ["ip", "-br", "link"]
    ).splitlines()

    data["addresses"] = run(
        ["ip", "-4", "addr", "show", "dev", "wlan0"]
    )

    routes = run(
        ["ip", "route", "show", "table", "all"]
    )

    data["routes"] = [
        line for line in routes.splitlines()
        if "default" in line
    ]

    properties = run(["getprop"]).splitlines()

    data["dns_properties"] = [
        line for line in properties
        if "dns" in line.lower()
    ]

    return data


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2, ensure_ascii=False))
