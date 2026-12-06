from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich import box
from modules.wifi import inspect

console = Console()

def pause():
    Prompt.ask("\nPressione Enter para voltar")

def header():
    console.clear()
    console.print(Panel(
        "[bold cyan]ONETOOL[/bold cyan]\n"
        "[white]ANDROID NETWORK DIAGNOSTICS[/white]\n"
        "[dim]Termux | ARM64 | KernelSU[/dim]",
        border_style="cyan"
    ))

def wifi_analyzer():
    data = inspect()
    wifi = data.get("wifi", {})

    table = Table(title="Wi-Fi Analyzer", box=box.ROUNDED)
    table.add_column("Propriedade", style="cyan")
    table.add_column("Valor", style="white")

    fields = {
        "SSID": wifi.get("ssid", "N/A"),
        "BSSID": wifi.get("bssid", "N/A"),
        "Sinal": f'{wifi.get("rssi", "N/A")} dBm',
        "Frequência": f'{wifi.get("frequency_mhz", "N/A")} MHz',
        "Velocidade": f'{wifi.get("link_speed_mbps", "N/A")} Mbps',
        "IP": wifi.get("ip", "N/A"),
        "Interface": data.get("interface", "N/A"),
        "Root": "Ativo" if data.get("root") else "Não confirmado",
    }

    for key, value in fields.items():
        table.add_row(key, str(value))

    console.print(table)
    pause()

def interfaces():
    data = inspect()
    table = Table(title="Network Interfaces", box=box.ROUNDED)
    table.add_column("Interface", style="cyan")
    table.add_column("Estado")

    for line in data.get("interfaces", []):
        parts = line.split()
        if len(parts) >= 2:
            table.add_row(parts[0], parts[1])

    console.print(table)
    pause()

def routes():
    data = inspect()
    console.print(Panel(
        "\n".join(data.get("routes", [])) or "Nenhuma rota padrão encontrada",
        title="Routing Table",
        border_style="cyan"
    ))
    pause()

def root_status():
    data = inspect()
    status = "[green]ROOT ATIVO[/green]" if data.get("root") else "[red]ROOT NÃO CONFIRMADO[/red]"
    console.print(Panel(status, title="KernelSU"))
    pause()

def dns_info():
    data = inspect()
    console.print(Panel(
        "\n".join(data.get("dns_properties", [])) or "Propriedades DNS não encontradas",
        title="DNS Information",
        border_style="cyan"
    ))
    pause()

def menu():
    while True:
        header()

        table = Table(box=box.SIMPLE)
        table.add_column("Opção", style="bright_cyan")
        table.add_column("Módulo")

        options = [
            ("1", "Wi-Fi Analyzer"),
            ("2", "Connection Monitor"),
            ("3", "Network Interfaces"),
            ("4", "Routing Table"),
            ("5", "DNS Information"),
            ("6", "Root Status"),
            ("7", "Diagnostic Reports"),
            ("8", "Settings"),
            ("0", "Exit"),
        ]

        for number, name in options:
            table.add_row(number, name)

        console.print(table)
        choice = Prompt.ask("OneTool", default="1")

        if choice in ("1", "2"):
            wifi_analyzer()
        elif choice == "3":
            interfaces()
        elif choice == "4":
            routes()
        elif choice == "5":
            dns_info()
        elif choice == "6":
            root_status()
        elif choice in ("7", "8"):
            console.print("[yellow]Em desenvolvimento.[/yellow]")
            pause()
        elif choice == "0":
            break
        else:
            console.print("[red]Opção inválida.[/red]")
            pause()

if __name__ == "__main__":
    menu()
