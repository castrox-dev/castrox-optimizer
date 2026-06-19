"""Motor central de otimizacao v3."""

from dataclasses import dataclass, field

from castrox.backup import backup_all
from castrox.bloatware import remove_bloatware
from castrox.cleanup import run_full_cleanup
from castrox.firewall import add_firewall_rules
from castrox.hardware import get_hardware_profile
from castrox.logger import log
from castrox.network import flush_dns, set_dns
from castrox.process_mgr import get_process_manager
from castrox.registry_tweaks import (
    apply_tweaks, filter_for_os, get_telemetry_tweak_ids,
    get_tweaks_for_profile, TWEAK_LIST,
)
from castrox.services import apply_services, get_services_for_profile, get_telemetry_service_names
from castrox.system_ops import create_restore_point, disable_visual_animations, optimize_disks, set_ultimate_performance
from castrox.telemetry import block_telemetry_hosts, disable_telemetry_tasks
from castrox.verify import verify_report


@dataclass
class OptimizeOptions:
    profile: str = "light"
    optimize_mode: str = "full"  # privacy | performance | full
    tweak_ids: list[str] = field(default_factory=list)
    service_names: list[str] = field(default_factory=list)
    cleanup: bool = True
    cleanup_update_cache: bool = False
    power_plan: bool = True
    visual_animations: bool = True
    disk_optimize: bool = True
    restore_point: bool = True
    backup: bool = True
    dns_preset: str | None = None
    bloatware_ids: list[str] = field(default_factory=list)
    telemetry_full: bool = True
    telemetry_hosts: bool = True
    firewall_block: bool = True
    verify_after: bool = True


class OptimizeEngine:
    def __init__(self):
        self.hardware = get_hardware_profile()
        self._pm = get_process_manager()

    def cancel(self):
        self._pm.cancel_all()

    @property
    def cancelled(self) -> bool:
        return self._pm.cancelled

    def _progress(self, cb, pct: float, msg: str):
        if cb:
            cb(pct, msg)
        log(msg)

    def _filter_ids(self, tweak_ids: list[str]) -> list[str]:
        return filter_for_os(tweak_ids, self.hardware.get("is_win11", False))

    def apply_mode(self, opts: OptimizeOptions) -> OptimizeOptions:
        mode = opts.optimize_mode
        if mode == "privacy":
            opts.tweak_ids = self._filter_ids(list(get_telemetry_tweak_ids()))
            opts.service_names = list(get_telemetry_service_names())
            opts.telemetry_full = True
            opts.telemetry_hosts = True
            opts.firewall_block = True
            opts.cleanup = False
            opts.power_plan = False
            opts.visual_animations = False
            opts.disk_optimize = False
            opts.bloatware_ids = []
        elif mode == "performance":
            tel_t = set(get_telemetry_tweak_ids())
            opts.tweak_ids = self._filter_ids([t["id"] for t in TWEAK_LIST if t["id"] not in tel_t and "notebook" in t["profiles"] or "aggressive" in t["profiles"]])
            opts.service_names = [s["name"] for s in get_services_for_profile("notebook")]
            opts.telemetry_full = False
            opts.cleanup = True
            opts.power_plan = True
            opts.visual_animations = True
            opts.disk_optimize = True
        # full = keep opts as passed
        return opts

    def build_profile_options(self, profile: str, extras: dict | None = None) -> OptimizeOptions:
        extras = extras or {}
        tweak_ids = [t["id"] for t in get_tweaks_for_profile(profile)]
        service_names = [s["name"] for s in get_services_for_profile(profile)]
        for tid in get_telemetry_tweak_ids():
            if tid not in tweak_ids:
                tweak_ids.append(tid)
        for sn in get_telemetry_service_names():
            if sn not in service_names:
                service_names.append(sn)
        if self.hardware["ram_gb"] <= 8 and profile != "gamer":
            for t in get_tweaks_for_profile("notebook"):
                if t["id"] not in tweak_ids:
                    tweak_ids.append(t["id"])
            for s in get_services_for_profile("notebook"):
                if s["name"] not in service_names:
                    service_names.append(s["name"])
        if self.hardware["has_ssd"] and "SysMain" in service_names:
            service_names = [n for n in service_names if n != "SysMain"]
        tweak_ids = self._filter_ids(tweak_ids)
        return OptimizeOptions(
            profile=profile,
            optimize_mode=extras.get("optimize_mode", "full"),
            tweak_ids=tweak_ids,
            service_names=service_names,
            cleanup=extras.get("cleanup", True),
            cleanup_update_cache=extras.get("cleanup_update_cache", False),
            power_plan=extras.get("power_plan", profile in ("gamer", "notebook", "aggressive", "dev")),
            visual_animations=extras.get("visual_animations", profile in ("notebook", "aggressive")),
            disk_optimize=extras.get("disk_optimize", True),
            restore_point=extras.get("restore_point", True),
            backup=extras.get("backup", True),
            dns_preset=extras.get("dns_preset"),
            bloatware_ids=extras.get("bloatware_ids", []),
            telemetry_full=extras.get("telemetry_full", True),
            telemetry_hosts=extras.get("telemetry_hosts", True),
            firewall_block=extras.get("firewall_block", True),
            verify_after=extras.get("verify_after", True),
        )

    def run(self, options: OptimizeOptions, progress_cb=None) -> list[str]:
        self._pm.reset()
        options = self.apply_mode(options)
        results = []
        steps = 14
        step = 0

        def next_step(msg: str) -> bool:
            nonlocal step
            if self.cancelled:
                results.append("[CANCELADO] Operacao interrompida")
                return False
            step += 1
            self._progress(progress_cb, min(step / steps, 0.99), msg)
            return True

        win = "Win11" if self.hardware.get("is_win11") else "Win10"
        results.append(f"[INFO] {win} | {self.hardware['ram_gb']}GB | SSD:{self.hardware['has_ssd']} | Modo:{options.optimize_mode}")

        if options.restore_point and next_step("Ponto de restauracao..."):
            results.extend(create_restore_point(f"CASTROX {options.profile}"))

        if options.backup and next_step("Backup completo..."):
            _, logs = backup_all(f"pre_{options.profile}")
            results.extend(logs)

        if options.tweak_ids and next_step("Registry tweaks..."):
            results.extend(apply_tweaks(options.tweak_ids))

        if options.telemetry_full and next_step("Tarefas + hosts telemetria..."):
            results.extend(disable_telemetry_tasks())
            if options.telemetry_hosts:
                results.extend(block_telemetry_hosts())
            if options.firewall_block:
                results.extend(add_firewall_rules())

        if options.service_names and next_step("Servicos..."):
            results.extend(apply_services(options.service_names))

        if options.power_plan and next_step("Energia..."):
            results.extend(set_ultimate_performance())

        if options.visual_animations and next_step("Animacoes..."):
            results.extend(disable_visual_animations())

        if options.disk_optimize and next_step("Discos..."):
            results.extend(optimize_disks(self.hardware))

        if options.cleanup and next_step("Limpeza..."):
            results.extend(run_full_cleanup(options.cleanup_update_cache))

        if next_step("DNS..."):
            if options.dns_preset:
                results.extend(set_dns(options.dns_preset))
            else:
                results.extend(flush_dns())

        if options.bloatware_ids and next_step("Bloatware..."):
            results.extend(remove_bloatware(options.bloatware_ids, progress_cb))

        if options.verify_after and options.tweak_ids and next_step("Verificando..."):
            results.extend(verify_report(options.tweak_ids))

        self._progress(progress_cb, 1.0, "Concluido!")
        results.append("=" * 42)
        results.append("[OK] CASTROX Optimizer v3.0 - Concluido!")
        results.append("[!] Reinicie o PC.")
        return results
