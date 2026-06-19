"""Relatorio pre-otimizacao."""

from castrox.optimizer_engine import OptimizeOptions
from castrox.registry_tweaks import get_tweak_by_id
from castrox.services import SERVICE_LIST
from castrox.telemetry import TELEMETRY_TASKS


def build_report(opts: OptimizeOptions, hardware: dict) -> dict:
    tweaks = [get_tweak_by_id(tid) for tid in opts.tweak_ids if get_tweak_by_id(tid)]
    services = [s for s in SERVICE_LIST if s["name"] in opts.service_names]
    return {
        "pc": f"{hardware.get('ram_gb', '?')}GB RAM | SSD:{hardware.get('has_ssd')} | {hardware.get('os', 'Windows')}",
        "mode": opts.optimize_mode,
        "profile": opts.profile,
        "registry_count": len(tweaks),
        "registry_items": [t["desc"] for t in tweaks[:20]],
        "registry_more": max(0, len(tweaks) - 20),
        "services_count": len(services),
        "services_items": [s["desc"] for s in services],
        "tasks_count": len(TELEMETRY_TASKS) if opts.telemetry_full else 0,
        "hosts_block": opts.telemetry_hosts,
        "firewall": opts.firewall_block,
        "cleanup": opts.cleanup,
        "power_plan": opts.power_plan,
        "restore_point": opts.restore_point,
        "backup": opts.backup,
        "bloatware_count": len(opts.bloatware_ids),
    }


def format_report_text(report: dict) -> str:
    lines = [
        f"PC: {report['pc']}",
        f"Modo otimizacao: {report['mode']}",
        f"Perfil: {report['profile']}",
        "",
        f"Registry: {report['registry_count']} tweaks",
    ]
    for item in report["registry_items"]:
        lines.append(f"  - {item}")
    if report["registry_more"]:
        lines.append(f"  ... e mais {report['registry_more']}")
    lines.append(f"\nServicos: {report['services_count']}")
    for item in report["services_items"]:
        lines.append(f"  - {item}")
    if report["tasks_count"]:
        lines.append(f"\nTarefas agendadas: {report['tasks_count']} serao desabilitadas")
    if report["hosts_block"]:
        lines.append("Hosts: bloqueio de telemetria")
    if report["firewall"]:
        lines.append("Firewall: regras anti-telemetria")
    if report["cleanup"]:
        lines.append("Limpeza: temporarios + lixeira + DNS")
    if report["power_plan"]:
        lines.append("Energia: Ultimate Performance")
    if report["restore_point"]:
        lines.append("Ponto de restauracao: SIM")
    if report["backup"]:
        lines.append("Backup automatico: SIM")
    if report["bloatware_count"]:
        lines.append(f"Bloatware: {report['bloatware_count']} apps")
    lines.append("\nRecomendado: reiniciar apos otimizar.")
    return "\n".join(lines)
