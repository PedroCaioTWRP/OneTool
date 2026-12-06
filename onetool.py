#!/usr/bin/env python3
import argparse
import json
import logging
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

VERSION = "1.0.0"
LOG = logging.getLogger("onetool")

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt
    console = Console()
except ImportError:
    Console = None
    console = None


def run(command, timeout=8):
    try:
        p = subprocess.run(
            command, capture_output=True, text=True,
            timeout=timeout, check=False
        )
        return p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def root_status():
    result = run(["su", "-c", "id"])
    return "ROOT" if "uid=0" in result else "SEM ROOT"


def inspect_network():
    data = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "root": root_status(),
        "wifi": {},
        "interfaces": [],
        "addresses": "",
        "routes": [],
        "dns": [],
        "gateway": None,
    }

    wifi_cmd = shutil.which("termux-wifi-connectioninfo")
    if wifi_cmd:
        output = run([wifi_cmd])
        try:
            data["wifi"] = json.loads(output) if output else {}
        except json.JSONDecodeError:
            data["wifi"] = {"error": "Resposta inválida"}

    ip = shutil.which("ip")
    if ip:
        data["interfaces"] = run([ip, "-br", "link"]).splitlines()
        data["addresses"] = run([ip, "-4", "addr", "show"]).splitlines()
        routes = run([ip, "route", "show", "table", "all"])
        data["routes"] = routes.splitlines()
        for line in data["routes"]:
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "default" and parts[1] == "via":
                data["gateway"] = parts[2]
                break

    props = run(["getprop"]).splitlines()
    data["dns"] = [
        line.strip() for line in props
        if "dns" in line.lower()
    ]

    resolv = Path("/etc/resolv.conf")
    if resolv.exists():
        try:
            data["dns"].extend(resolv.read_text().splitlines())
        except OSError:
            pass

    return data


def show_report(data):
    if console:
        table = Table(title="OneTool — Diagnóstico de rede")
        table.add_column("Campo", style="cyan")
        table.add_column("Resultado")
        wifi = data.get("wifi", {})
        table.add_row("Root", data["root"])
        table.add_row("SSID", str(wifi.get("ssid", "Indisponível")))
        table.add_row("Sinal", str(wifi.get("rssi", "Indisponível")) + " dBm")
        table.add_row("IP", str(wifi.get("ip", "Indisponível")))
        table.add_row("Gateway", str(data.get("gateway") or "Não identificado"))
        table.add_row("Interface", "wlan0" if any("wlan0" in x for x in data["interfaces"]) else "Não identificada")
        console.print(table)
        console.print(Panel(
            "\n".join(data["interfaces"]) or "Nenhuma interface encontrada",
            title="Interfaces"
        ))
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))


def save_report(data):
    folder = Path("reports")
    folder.mkdir(exist_ok=True)
    filename = folder / ("report-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".json")
    filename.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return filename


def smoke():
    if console:
        console.print(Panel("OneTool v" + VERSION + "\nTeste de interface concluído.", title="OneTool"))
    else:
        print("OneTool v" + VERSION + " — smoke test OK")
    return 0


def menu():
    while True:
        if console:
            console.print(Panel(
                "[bold cyan]OneTool[/bold cyan]  v" + VERSION +
                "\nDiagnóstico Wi-Fi e rede local • Termux",
                border_style="cyan"
            ))
            console.print(
                " [1] Diagnóstico de rede\n"
                " [2] Monitor de sinal (atualizar manualmente)\n"
                " [3] Interfaces e rotas\n"
                " [4] Informações DNS\n"
                " [5] Estado do root\n"
                " [6] Exportar relatório JSON\n"
                " [q] Sair"
            )
        else:
            print("\nOneTool v" + VERSION)
            print("1 Diagnóstico | 2 Sinal | 3 Interfaces/rotas")
            print("4 DNS | 5 Root | 6 Relatório | q Sair")

        choice = input("\nOneTool > ").strip().lower()
        if choice == "q":
            break

        data = inspect_network()

        if choice in ("1", "2"):
            show_report(data)
        elif choice == "3":
            print("\n".join(data["interfaces"] + data["routes"]) or "Sem dados")
        elif choice == "4":
            print("\n".join(data["dns"]) or "DNS não exposto pelo sistema")
        elif choice == "5":
            print("Estado:", data["root"])
        elif choice == "6":
            print("Relatório salvo em:", save_report(data))
        else:
            print("Opção inválida.")


def main():
    parser = argparse.ArgumentParser(description="OneTool — Android network diagnostics")
    parser.add_argument("--version", action="version", version="OneTool " + VERSION)
    parser.add_argument("--smoke", action="store_true", help="Testa a interface sem diagnosticar")
    parser.add_argument("--quiet", action="store_true", help="Oculta logs")
    parser.add_argument("--debug", action="store_true", help="Ativa logs detalhados")
    parser.add_argument("--trace", action="store_true", help="Ativa logs de rastreamento")
    parser.add_argument("--report", action="store_true", help="Gera relatório JSON")
    args = parser.parse_args()

    level = logging.WARNING
    if args.debug:
        level = logging.DEBUG
    if args.trace:
        level = logging.NOTSET
    if args.quiet:
        level = logging.CRITICAL
    logging.basicConfig(level=level)

    if args.smoke:
        return smoke()

    if args.report:
        data = inspect_network()
        print(save_report(data))
        return 0

    menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
