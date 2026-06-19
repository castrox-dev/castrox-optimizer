"""
CASTROX Optimizer v3.0 - GUI completa
Portatil para qualquer PC Windows 10/11
"""

import os
import threading
import tkinter as tk
from tkinter import messagebox, filedialog

import customtkinter as ctk

from castrox.admin import is_admin, run_as_admin
from castrox.backup import backup_all, list_backups, restore_backup, get_last_backup_path
from castrox.bloatware import list_bloatware, remove_bloatware, winget_available
from castrox.cleanup import format_size, run_full_cleanup
from castrox.config import APP_AUTHOR, APP_NAME, APP_TAGLINE, APP_VERSION, BACKUP_DIR, COLORS, PROFILE_LABELS, OPTIMIZE_MODES, LOG_DIR
from castrox.hardware import get_hardware_profile, get_live_stats
from castrox.logger import get_log_path, log
from castrox.maintenance import run_chkdsk, run_dism, run_sfc
from castrox.network import flush_dns, reset_dns_dhcp, set_dns
from castrox.optimizer_engine import OptimizeEngine, OptimizeOptions
from castrox.registry_tweaks import TWEAK_LIST, apply_tweaks, get_tweaks_by_category, get_telemetry_tweak_ids
from castrox.services import SERVICE_LIST, apply_services, get_all_services_info, get_services_by_category, get_telemetry_service_names
from castrox.startup_mgr import disable_startup_item, enable_startup_item, list_startup_items
from castrox.system_ops import create_restore_point
from castrox.profiles_io import export_profile, import_profile, list_profiles
from castrox.ram import clear_standby_list
from castrox.report import build_report, format_report_text
from castrox.telemetry import apply_full_telemetry_removal
from castrox.updater import check_for_updates

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class CastroXOptimizerV3(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION} | {APP_AUTHOR}")
        self.geometry("1024x700")
        self.minsize(900, 620)
        self.configure(fg_color=COLORS["bg"])

        self.engine = OptimizeEngine()
        self.hw = self.engine.hardware
        self._tweak_vars: dict[str, tk.BooleanVar] = {}
        self._service_vars: dict[str, tk.BooleanVar] = {}
        self._bloat_vars: dict[str, tk.BooleanVar] = {}
        self._optimize_mode = tk.StringVar(value=OPTIMIZE_MODES["full"])
        self._mode_by_label = {v: k for k, v in OPTIMIZE_MODES.items()}
        self._worker: threading.Thread | None = None
        self._live_job = None

        self._init_checkbox_state()
        self._build_ui()
        self._navigate("dashboard")
        self._start_live_updates()

    def _init_checkbox_state(self):
        profile = self.hw["suggested_profile"]
        profile_tweak_ids = {t["id"] for t in TWEAK_LIST if profile in t["profiles"]}
        profile_svc = {s["name"] for s in SERVICE_LIST if profile in s["profiles"]}
        tel_tweaks = set(get_telemetry_tweak_ids())
        tel_svcs = set(get_telemetry_service_names())
        for t in TWEAK_LIST:
            # Telemetria sempre marcada por padrao em qualquer PC
            default = t["id"] in profile_tweak_ids or t["id"] in tel_tweaks
            self._tweak_vars[t["id"]] = tk.BooleanVar(value=default)
        for s in SERVICE_LIST:
            default = s["name"] in profile_svc or s["name"] in tel_svcs
            self._service_vars[s["name"]] = tk.BooleanVar(value=default)
        for item in list_bloatware():
            self._bloat_vars[item["id"]] = tk.BooleanVar(value=item["installed"])

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        sb = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=COLORS["surface"])
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)

        ctk.CTkLabel(sb, text="CASTROX", font=ctk.CTkFont(size=24, weight="bold"), text_color=COLORS["accent"]).pack(pady=(20, 0))
        ctk.CTkLabel(sb, text="DEV Optimizer v3", font=ctk.CTkFont(size=11), text_color=COLORS["text_dim"]).pack()
        ctk.CTkLabel(sb, text=APP_TAGLINE, font=ctk.CTkFont(size=10), text_color=COLORS["success"]).pack(pady=(0, 12))

        nav = [
            ("dashboard", "Dashboard"),
            ("telemetry", "Telemetria"),
            ("profiles", "Perfis"),
            ("tweaks", "Registry"),
            ("services", "Servicos"),
            ("startup", "Startup"),
            ("cleanup", "Limpeza"),
            ("network", "Rede"),
            ("bloatware", "Bloatware"),
            ("maintenance", "Manutencao"),
            ("backup", "Backup"),
            ("logs", "Logs"),
        ]
        self._nav_btns = {}
        for k, lbl in nav:
            b = ctk.CTkButton(sb, text=f"  {lbl}", anchor="w", height=34, fg_color="transparent",
                              hover_color=COLORS["surface2"], text_color=COLORS["text"],
                              font=ctk.CTkFont(size=12), command=lambda x=k: self._navigate(x))
            b.pack(fill="x", padx=10, pady=1)
            self._nav_btns[k] = b

        admin_c = COLORS["success"] if is_admin() else COLORS["danger"]
        ctk.CTkLabel(sb, text="ADMIN" if is_admin() else "SEM ADMIN", font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=admin_c).pack(side="bottom", pady=(0, 6))
        if not is_admin():
            ctk.CTkButton(sb, text="Elevar Admin", height=28, fg_color=COLORS["danger"],
                          command=run_as_admin).pack(side="bottom", padx=10, pady=(0, 12), fill="x")

        # Main
        main = ctk.CTkFrame(self, fg_color=COLORS["bg"])
        main.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        self._title = ctk.CTkLabel(main, text="", font=ctk.CTkFont(size=20, weight="bold"),
                                   text_color=COLORS["text"], anchor="w")
        self._title.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self._body = ctk.CTkScrollableFrame(main, fg_color=COLORS["surface"], corner_radius=10)
        self._body.grid(row=1, column=0, sticky="nsew")
        self._body.grid_columnconfigure(0, weight=1)

        # Bottom bar
        bot = ctk.CTkFrame(main, fg_color=COLORS["surface2"], corner_radius=8)
        bot.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        bot.grid_columnconfigure(0, weight=1)

        self._progress = ctk.CTkProgressBar(bot, height=8)
        self._progress.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 2))
        self._progress.set(0)

        self._status = ctk.CTkLabel(bot, text="Pronto", font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"], anchor="w")
        self._status.grid(row=1, column=0, sticky="ew", padx=10)

        self._log = ctk.CTkTextbox(bot, height=90, font=ctk.CTkFont(family="Consolas", size=10),
                                   fg_color=COLORS["surface2"], text_color=COLORS["success"])
        self._log.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 8))

        btn_row = ctk.CTkFrame(bot, fg_color="transparent")
        btn_row.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 8))
        ctk.CTkOptionMenu(btn_row, variable=self._optimize_mode, values=list(OPTIMIZE_MODES.values()),
                          width=200, command=lambda v: None,
                          dynamic_resizing=False).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="OTIMIZAR", width=120, height=36,
                      fg_color=COLORS["accent"], text_color=COLORS["bg"],
                      font=ctk.CTkFont(weight="bold"), command=self._run_selected).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="Cancelar", width=90, height=36, fg_color=COLORS["surface"],
                      command=self._cancel).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="Reverter Backup", width=130, height=36, fg_color=COLORS["warning"],
                      command=self._revert).pack(side="right", padx=4)

    def _clear(self):
        for w in self._body.winfo_children():
            w.destroy()

    def _navigate(self, page: str):
        for k, b in self._nav_btns.items():
            b.configure(fg_color=COLORS["surface2"] if k == page else "transparent",
                        text_color=COLORS["accent"] if k == page else COLORS["text"])
        pages = {
            "dashboard": self._page_dashboard,
            "telemetry": self._page_telemetry,
            "profiles": self._page_profiles,
            "tweaks": self._page_tweaks,
            "services": self._page_services,
            "startup": self._page_startup,
            "cleanup": self._page_cleanup,
            "network": self._page_network,
            "bloatware": self._page_bloatware,
            "maintenance": self._page_maintenance,
            "backup": self._page_backup,
            "logs": self._page_logs,
        }
        pages.get(page, self._page_dashboard)()

    def _log_msg(self, msg: str):
        self._log.insert("end", msg + "\n")
        self._log.see("end")
        log(msg)

    def _set_progress(self, pct: float, status: str):
        self._progress.set(max(0, min(1, pct)))
        self._status.configure(text=status)

    def _run_async(self, func, label: str = ""):
        if self._worker and self._worker.is_alive():
            messagebox.showwarning("Aguarde", "Ja existe uma operacao em andamento.")
            return

        def worker():
            self.after(0, lambda: self._set_progress(0, label or "Processando..."))
            try:
                result = func()
                if isinstance(result, list):
                    for r in result:
                        self.after(0, lambda m=r: self._log_msg(m))
            except Exception as e:
                self.after(0, lambda: self._log_msg(f"[ERRO] {e}"))
            self.after(0, lambda: self._set_progress(1, "Concluido"))

        self._worker = threading.Thread(target=worker, daemon=True)
        self._worker.start()

    def _cancel(self):
        self.engine.cancel()
        self._log_msg("[!] Cancelamento solicitado...")

    def _revert(self):
        if not is_admin():
            messagebox.showwarning("Admin", "Execute como Administrador.")
            return
        if messagebox.askyesno("Reverter", "Restaurar configuracoes do ultimo backup?"):
            self._run_async(restore_backup)

    def _run_selected(self):
        if not is_admin():
            messagebox.showwarning("Admin", "Execute como Administrador.")
            return
        tweak_ids = [tid for tid, v in self._tweak_vars.items() if v.get()]
        svc_names = [n for n, v in self._service_vars.items() if v.get()]
        bloat = [bid for bid, v in self._bloat_vars.items() if v.get()]
        opts = OptimizeOptions(
            profile="custom",
            optimize_mode=self._mode_by_label.get(self._optimize_mode.get(), "full"),
            tweak_ids=tweak_ids,
            service_names=svc_names,
            bloatware_ids=bloat,
            telemetry_full=True,
            telemetry_hosts=True,
            firewall_block=True,
            verify_after=True,
        )
        report = build_report(opts, self.hw)
        report_text = format_report_text(report)
        if not messagebox.askyesno("Relatorio Pre-Otimizacao", report_text + "\n\nContinuar?"):
            return

        def run():
            def prog(pct, msg):
                self.after(0, lambda: self._set_progress(pct, msg))
                self.after(0, lambda m=msg: self._log_msg(m))
            return self.engine.run(opts, prog)

        self._run_async(run)

    def _apply_profile(self, profile: str):
        if not is_admin():
            messagebox.showwarning("Admin", "Execute como Administrador.")
            return
        label = PROFILE_LABELS.get(profile, profile)
        if not messagebox.askyesno("Perfil", f"Aplicar perfil '{label}' neste PC?\nHardware: {self.hw['ram_gb']}GB RAM, SSD={self.hw['has_ssd']}"):
            return
        opts = self.engine.build_profile_options(profile)

        def run():
            def prog(pct, msg):
                self.after(0, lambda: self._set_progress(pct, msg))
                self.after(0, lambda m=msg: self._log_msg(m))
            return self.engine.run(opts, prog)

        self._run_async(run)

    def _start_live_updates(self):
        def tick():
            if hasattr(self, "_dash_labels") and self._dash_labels:
                try:
                    s = get_live_stats()
                    self._dash_labels["cpu"].configure(text=f"{s['cpu_percent']:.0f}%")
                    self._dash_labels["ram"].configure(text=f"{s['ram_percent']:.0f}%")
                    self._dash_labels["disk"].configure(text=f"{s['disk_free_gb']:.0f} GB livres")
                except Exception:
                    pass
            self._live_job = self.after(3000, tick)
        tick()

    # ---- Pages ----

    def _page_dashboard(self):
        self._clear()
        self._title.configure(text="Dashboard")
        self._dash_labels = {}

        cards = ctk.CTkFrame(self._body, fg_color="transparent")
        cards.pack(fill="x", padx=12, pady=12)
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1)

        live = get_live_stats()
        stats = [
            ("cpu", "CPU", f"{live['cpu_percent']:.0f}%"),
            ("ram", "RAM", f"{live['ram_percent']:.0f}%"),
            ("disk", "Disco", f"{live['disk_free_gb']:.0f} GB"),
            ("profile", "Perfil", PROFILE_LABELS.get(self.hw["suggested_profile"], "?")),
        ]
        for i, (key, title, val) in enumerate(stats):
            c = ctk.CTkFrame(cards, fg_color=COLORS["surface2"], corner_radius=8)
            c.grid(row=0, column=i, padx=4, pady=4, sticky="nsew")
            ctk.CTkLabel(c, text=title, text_color=COLORS["text_dim"], font=ctk.CTkFont(size=11)).pack(pady=(10, 0))
            lbl = ctk.CTkLabel(c, text=val, text_color=COLORS["accent"], font=ctk.CTkFont(size=22, weight="bold"))
            lbl.pack(pady=(0, 10))
            self._dash_labels[key] = lbl

        info = (
            f"OS: {self.hw['os']}  |  CPU: {self.hw['cores']}c/{self.hw['threads']}t  |  "
            f"RAM: {self.hw['ram_gb']} GB  |  {'Notebook' if self.hw['is_notebook'] else 'Desktop'}\n"
            f"Discos: {', '.join(d['name'] + ' (' + d['type'] + ')' for d in self.hw['disks'])}\n"
            f"Perfil sugerido: {PROFILE_LABELS.get(self.hw['suggested_profile'], '?')}  |  Backup: {BACKUP_DIR}"
        )
        ctk.CTkLabel(self._body, text=info, text_color=COLORS["text"], font=ctk.CTkFont(size=11),
                     justify="left", wraplength=800).pack(padx=16, pady=8, anchor="w")

        ctk.CTkLabel(self._body, text="Top processos (RAM):", text_color=COLORS["text_dim"],
                     font=ctk.CTkFont(size=11)).pack(padx=16, anchor="w")
        for p in live["top_processes"]:
            ctk.CTkLabel(self._body, text=f"  {p['name']}: {p['ram_mb']} MB", text_color=COLORS["text"],
                         font=ctk.CTkFont(size=11)).pack(padx=16, anchor="w")

        ctk.CTkButton(self._body, text=f"APLICAR PERFIL SUGERIDO ({PROFILE_LABELS.get(self.hw['suggested_profile'])})",
                      height=44, fg_color=COLORS["success"], text_color=COLORS["bg"],
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=lambda: self._apply_profile(self.hw["suggested_profile"])).pack(padx=16, pady=8, fill="x")

        ctk.CTkButton(self._body, text="REMOVER TODA TELEMETRIA",
                      height=44, fg_color=COLORS["danger"], text_color=COLORS["bg"],
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=self._apply_full_telemetry).pack(padx=16, pady=4, fill="x")

        row2 = ctk.CTkFrame(self._body, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=4)
        ctk.CTkButton(row2, text="Liberar RAM", height=36, fg_color=COLORS["surface2"],
                      command=lambda: self._run_async(clear_standby_list)).pack(side="left", padx=4, expand=True, fill="x")
        ctk.CTkButton(row2, text="Verificar Updates", height=36, fg_color=COLORS["surface2"],
                      command=self._check_updates).pack(side="left", padx=4, expand=True, fill="x")

    def _apply_full_telemetry(self):
        if not is_admin():
            messagebox.showwarning("Admin", "Execute como Administrador.")
            return
        if not messagebox.askyesno("Telemetria", "Remover TODA telemetria?\n\n- 35+ chaves registry\n- 10+ servicos\n- Tarefas agendadas\n- Bloqueio hosts\n\nBackup sera criado antes."):
            return

        def run():
            from castrox.backup import backup_all
            from castrox.system_ops import create_restore_point
            results = create_restore_point("CASTROX - Antes telemetria")
            _, logs = backup_all("pre_telemetry")
            results.extend(logs)
            results.extend(apply_full_telemetry_removal(include_hosts=True))
            from castrox.firewall import add_firewall_rules
            results.extend(add_firewall_rules())
            results.append("[!] Reinicie o PC.")
            return results

        self._run_async(run, "Removendo telemetria...")

    def _page_telemetry(self):
        self._clear()
        self._title.configure(text="Telemetria e Privacidade")
        ctk.CTkLabel(
            self._body,
            text="Remocao completa de telemetria Microsoft: registry, servicos, tarefas e hosts.\n"
                 "Funciona em qualquer PC Windows 10/11. Todas as opcoes ja vem marcadas por padrao.",
            text_color=COLORS["text"], font=ctk.CTkFont(size=12), justify="left", wraplength=750,
        ).pack(padx=16, pady=12, anchor="w")

        ctk.CTkButton(self._body, text="REMOVER TODA TELEMETRIA AGORA", height=50,
                      fg_color=COLORS["danger"], font=ctk.CTkFont(size=16, weight="bold"),
                      command=self._apply_full_telemetry).pack(padx=16, pady=8, fill="x")

        ctk.CTkLabel(self._body, text="Registry (telemetria):", text_color=COLORS["accent"],
                     font=ctk.CTkFont(size=12, weight="bold")).pack(padx=16, pady=(12, 4), anchor="w")
        for t in get_tweaks_by_category().get("telemetry", []):
            row = ctk.CTkFrame(self._body, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=1)
            ctk.CTkCheckBox(row, text=t["desc"], variable=self._tweak_vars[t["id"]],
                            font=ctk.CTkFont(size=11)).pack(side="left")

        ctk.CTkLabel(self._body, text="Servicos (telemetria):", text_color=COLORS["accent"],
                     font=ctk.CTkFont(size=12, weight="bold")).pack(padx=16, pady=(12, 4), anchor="w")
        for svc in get_services_by_category().get("telemetry", []):
            info = next((x for x in get_all_services_info() if x["name"] == svc["name"]), None)
            if not info or not info.get("exists"):
                continue
            row = ctk.CTkFrame(self._body, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=1)
            ctk.CTkCheckBox(row, text=f"{svc['desc']} ({svc['name']})", variable=self._service_vars[svc["name"]],
                            font=ctk.CTkFont(size=11)).pack(side="left")

        items = [
            "Desabilita tarefas: Compatibility Appraiser, CEIP, Feedback, Maps...",
            "Bloqueia dominios telemetry no arquivo hosts",
            "Desativa Cortana, Spotlight, sugestoes, Activity History",
            "AllowTelemetry = 0 em todas as chaves de politica",
        ]
        ctk.CTkLabel(self._body, text="Tambem inclui:", text_color=COLORS["text_dim"],
                     font=ctk.CTkFont(size=11, weight="bold")).pack(padx=16, pady=(16, 4), anchor="w")
        for item in items:
            ctk.CTkLabel(self._body, text=f"  - {item}", text_color=COLORS["text_dim"],
                         font=ctk.CTkFont(size=10)).pack(padx=16, anchor="w")

    def _page_profiles(self):
        self._clear()
        self._title.configure(text="Perfis de Otimizacao")
        descs = {
            "light": "Telemetria off, privacidade basica, limpeza. Seguro para qualquer PC.",
            "dev": "Modo dev, caminhos longos, tema escuro. Ideal para programadores.",
            "gamer": "Game Mode on, prioridade CPU, telemetria off. Mantem servicos Xbox.",
            "notebook": "Max economia RAM/CPU. Desativa indexacao, SysMain, apps background.",
            "aggressive": "Tudo ativado. Max performance. Use com cautela.",
        }
        for pid, label in PROFILE_LABELS.items():
            f = ctk.CTkFrame(self._body, fg_color=COLORS["surface2"], corner_radius=8)
            f.pack(fill="x", padx=12, pady=4)
            row = ctk.CTkFrame(f, fg_color="transparent")
            row.pack(fill="x", padx=10, pady=8)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]).pack(side="left")
            if pid == self.hw["suggested_profile"]:
                ctk.CTkLabel(row, text="  RECOMENDADO", text_color=COLORS["success"], font=ctk.CTkFont(size=10)).pack(side="left")
            ctk.CTkLabel(f, text=descs.get(pid, ""), text_color=COLORS["text_dim"], font=ctk.CTkFont(size=11),
                         wraplength=700, justify="left").pack(padx=10, anchor="w")
            ctk.CTkButton(f, text="Aplicar", width=100, height=30, fg_color=COLORS["accent"],
                          command=lambda p=pid: self._apply_profile(p)).pack(padx=10, pady=(0, 4), anchor="e")

        ctk.CTkLabel(self._body, text="Perfis customizados:", text_color=COLORS["accent"],
                     font=ctk.CTkFont(size=12, weight="bold")).pack(padx=12, pady=(16, 4), anchor="w")
        ctk.CTkButton(self._body, text="Exportar selecao atual como perfil...", height=36,
                      command=self._export_profile).pack(padx=12, pady=4, fill="x")

        def import_p():
            path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
            if path:
                data, logs = import_profile(path)
                for r in logs:
                    self._log_msg(r)
                if data:
                    for tid in self._tweak_vars:
                        self._tweak_vars[tid].set(tid in data.get("tweak_ids", []))
                    for sn in self._service_vars:
                        self._service_vars[sn].set(sn in data.get("service_names", []))
                    messagebox.showinfo("Perfil", f"Perfil '{data.get('name')}' carregado!")
        ctk.CTkButton(self._body, text="Importar perfil JSON...", height=36,
                      command=import_p).pack(padx=12, pady=4, fill="x")
        for p in list_profiles()[:5]:
            ctk.CTkLabel(self._body, text=f"  {p}", text_color=COLORS["text_dim"],
                         font=ctk.CTkFont(size=10)).pack(padx=12, anchor="w")

    def _page_tweaks(self):
        self._clear()
        self._title.configure(text="Registry Tweaks")
        ctk.CTkLabel(self._body, text="Marque os tweaks e clique 'Otimizar Selecionado' abaixo.",
                     text_color=COLORS["text_dim"], font=ctk.CTkFont(size=11)).pack(padx=12, pady=4, anchor="w")
        cat_labels = {
            "telemetry": "TELEMETRIA / PRIVACIDADE",
            "performance": "PERFORMANCE",
            "visual": "VISUAL",
            "dev": "DESENVOLVEDOR",
            "network": "REDE",
            "privacy": "PRIVACIDADE",
        }
        for cat, tweaks in get_tweaks_by_category().items():
            if not tweaks:
                continue
            label = cat_labels.get(cat, cat.upper())
            ctk.CTkLabel(self._body, text=label, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["accent"]).pack(padx=12, pady=(8, 2), anchor="w")
            for t in tweaks:
                risk_c = COLORS["success"] if t["risk"] == "low" else COLORS["warning"]
                row = ctk.CTkFrame(self._body, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=1)
                ctk.CTkCheckBox(row, text=t["desc"], variable=self._tweak_vars[t["id"]],
                                font=ctk.CTkFont(size=11), text_color=COLORS["text"]).pack(side="left")
                ctk.CTkLabel(row, text=f" [{t['risk']}]", text_color=risk_c, font=ctk.CTkFont(size=9)).pack(side="left")

    def _page_services(self):
        self._clear()
        self._title.configure(text="Servicos Windows")
        cat_labels = {
            "telemetry": "TELEMETRIA",
            "privacy": "PRIVACIDADE",
            "xbox": "XBOX",
            "performance": "PERFORMANCE",
            "optional": "OPCIONAIS (cuidado)",
        }
        for cat, label in cat_labels.items():
            svcs = get_services_by_category().get(cat, [])
            if not svcs:
                continue
            ctk.CTkLabel(self._body, text=label, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["accent"]).pack(padx=12, pady=(10, 2), anchor="w")
            for svc in svcs:
                info = next((x for x in get_all_services_info() if x["name"] == svc["name"]), svc)
                if not info.get("exists", True):
                    continue
                row = ctk.CTkFrame(self._body, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=2)
                ctk.CTkCheckBox(row, text=f"{svc['desc']} ({svc['name']})", variable=self._service_vars[svc["name"]],
                                font=ctk.CTkFont(size=11)).pack(side="left")
                ctk.CTkLabel(row, text=f"  [{info.get('current_startup', '?')}]", text_color=COLORS["text_dim"],
                             font=ctk.CTkFont(size=10)).pack(side="left")
                if svc.get("optional"):
                    ctk.CTkLabel(row, text=" OPCIONAL", text_color=COLORS["danger"], font=ctk.CTkFont(size=9)).pack(side="left")

    def _page_startup(self):
        self._clear()
        self._title.configure(text="Programas na Inicializacao")
        items = list_startup_items()
        if not items:
            ctk.CTkLabel(self._body, text="Nenhum item encontrado.", text_color=COLORS["text_dim"]).pack(padx=12, pady=12)
            return
        for item in items:
            row = ctk.CTkFrame(self._body, fg_color=COLORS["surface2"], corner_radius=6)
            row.pack(fill="x", padx=12, pady=3)
            status = "ATIVO" if item["enabled"] else "DESATIVADO"
            color = COLORS["warning"] if item["enabled"] else COLORS["success"]
            ctk.CTkLabel(row, text=f"{item['name']}  [{status}]", text_color=color,
                         font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=8, pady=(6, 0))
            ctk.CTkLabel(row, text=item["command"][:80], text_color=COLORS["text_dim"],
                         font=ctk.CTkFont(size=9)).pack(anchor="w", padx=8)
            if item["enabled"]:
                ctk.CTkButton(row, text="Desabilitar", width=90, height=26, fg_color=COLORS["danger"],
                              command=lambda i=item: self._toggle_startup(i, False)).pack(anchor="e", padx=8, pady=4)
            else:
                ctk.CTkButton(row, text="Reabilitar", width=90, height=26, fg_color=COLORS["success"],
                              command=lambda i=item: self._toggle_startup(i, True)).pack(anchor="e", padx=8, pady=4)

    def _toggle_startup(self, item, enable: bool):
        def op():
            if enable:
                ok, msg = enable_startup_item(item["name"], item["hive"], item["path"], item["command"])
            else:
                ok, msg = disable_startup_item(item["name"], item["hive"], item["path"], item["command"])
            return [f"[{'OK' if ok else 'ERRO'}] {msg}"]
        self._run_async(op)
        self.after(1500, self._page_startup)

    def _page_cleanup(self):
        self._clear()
        self._title.configure(text="Limpeza")
        for label, fn in [
            ("Limpar temporarios + lixeira + DNS", lambda: run_full_cleanup(False)),
            ("Limpar + cache Windows Update", lambda: run_full_cleanup(True)),
        ]:
            ctk.CTkButton(self._body, text=label, height=38, fg_color=COLORS["surface2"],
                          command=lambda f=fn, l=label: self._run_async(f, l)).pack(padx=12, pady=4, fill="x")

    def _page_network(self):
        self._clear()
        self._title.configure(text="Rede e DNS")
        for name, preset in [("Cloudflare (1.1.1.1)", "cloudflare"), ("Google (8.8.8.8)", "google"), ("Quad9 (9.9.9.9)", "quad9")]:
            ctk.CTkButton(self._body, text=f"DNS {name}", height=36, fg_color=COLORS["accent"],
                          command=lambda p=preset: self._run_async(lambda: set_dns(p), f"DNS {p}")).pack(padx=12, pady=4, fill="x")
        ctk.CTkButton(self._body, text="Restaurar DNS automatico (DHCP)", height=36,
                      command=lambda: self._run_async(reset_dns_dhcp)).pack(padx=12, pady=4, fill="x")
        ctk.CTkButton(self._body, text="Limpar cache DNS", height=36,
                      command=lambda: self._run_async(flush_dns)).pack(padx=12, pady=4, fill="x")

    def _page_bloatware(self):
        self._clear()
        self._title.configure(text="Bloatware")
        if not winget_available():
            ctk.CTkLabel(self._body, text="winget nao encontrado neste PC.\nInstale o App Installer da Microsoft Store.",
                         text_color=COLORS["warning"], font=ctk.CTkFont(size=12)).pack(padx=12, pady=12)
            return
        ctk.CTkLabel(self._body, text="Apps detectados (requer winget):", text_color=COLORS["text_dim"]).pack(padx=12, anchor="w")
        for item in list_bloatware():
            row = ctk.CTkFrame(self._body, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=1)
            ctk.CTkCheckBox(row, text=item["name"], variable=self._bloat_vars[item["id"]],
                            font=ctk.CTkFont(size=11)).pack(side="left")
            st = "instalado" if item["installed"] else "nao instalado"
            ctk.CTkLabel(row, text=f"  ({st})", text_color=COLORS["text_dim"], font=ctk.CTkFont(size=9)).pack(side="left")

    def _page_maintenance(self):
        self._clear()
        self._title.configure(text="Manutencao do Sistema")
        ctk.CTkLabel(self._body, text="Operacoes demoradas - nao feche o programa.", text_color=COLORS["warning"],
                     font=ctk.CTkFont(size=11)).pack(padx=12, pady=4, anchor="w")
        for label, fn in [
            ("SFC /scannow (verificar arquivos sistema)", run_sfc),
            ("DISM RestoreHealth", run_dism),
            ("CHKDSK C: /scan", run_chkdsk),
        ]:
            ctk.CTkButton(self._body, text=label, height=38, fg_color=COLORS["surface2"],
                          command=lambda f=fn, l=label: self._run_async(f, l)).pack(padx=12, pady=4, fill="x")

    def _page_backup(self):
        self._clear()
        self._title.configure(text="Backup e Restauracao")
        last = get_last_backup_path()
        ctk.CTkLabel(self._body, text=f"Pasta: {BACKUP_DIR}\nUltimo backup: {last or 'nenhum'}",
                     text_color=COLORS["text"], font=ctk.CTkFont(size=11), justify="left").pack(padx=12, pady=8, anchor="w")
        ctk.CTkButton(self._body, text="Criar Backup Agora", height=38, fg_color=COLORS["accent"],
                      command=lambda: self._run_async(lambda: backup_all("manual")[1])).pack(padx=12, pady=4, fill="x")
        ctk.CTkButton(self._body, text="Criar Ponto de Restauracao", height=38,
                      command=lambda: self._run_async(create_restore_point)).pack(padx=12, pady=4, fill="x")
        ctk.CTkButton(self._body, text="REVERTER Ultimo Backup", height=44, fg_color=COLORS["warning"],
                      font=ctk.CTkFont(weight="bold"), command=self._revert).pack(padx=12, pady=8, fill="x")

        def pick_restore():
            path = filedialog.askopenfilename(initialdir=BACKUP_DIR, filetypes=[("JSON", "*.json")])
            if path:
                self._run_async(lambda: restore_backup(path))
        ctk.CTkButton(self._body, text="Restaurar backup especifico...", height=36,
                      command=pick_restore).pack(padx=12, pady=4, fill="x")

        backups = list_backups()[:5]
        if backups:
            ctk.CTkLabel(self._body, text="Backups recentes:", text_color=COLORS["text_dim"]).pack(padx=12, pady=(12, 4), anchor="w")
            for b in backups:
                ctk.CTkLabel(self._body, text=f"  {b}", text_color=COLORS["text"], font=ctk.CTkFont(size=10)).pack(padx=12, anchor="w")

    def _page_logs(self):
        self._clear()
        self._title.configure(text="Logs do Sistema")
        ctk.CTkLabel(self._body, text=f"Pasta: {LOG_DIR}", text_color=COLORS["text_dim"]).pack(padx=12, pady=8, anchor="w")
        log_path = get_log_path()
        if os.path.isfile(log_path):
            with open(log_path, encoding="utf-8", errors="ignore") as f:
                content = f.read()[-8000:]
            tb = ctk.CTkTextbox(self._body, height=400, font=ctk.CTkFont(family="Consolas", size=10))
            tb.pack(padx=12, pady=8, fill="both", expand=True)
            tb.insert("1.0", content)
            tb.configure(state="disabled")
        else:
            ctk.CTkLabel(self._body, text="Nenhum log ainda.", text_color=COLORS["text"]).pack(padx=12, pady=12)
        ctk.CTkButton(self._body, text="Abrir pasta de logs", command=lambda: os.startfile(LOG_DIR)).pack(padx=12, pady=8)

    def _export_profile(self):
        name = ctk.CTkInputDialog(text="Nome do perfil:", title="Exportar Perfil").get_input()
        if not name:
            return
        tweak_ids = [tid for tid, v in self._tweak_vars.items() if v.get()]
        svc = [n for n, v in self._service_vars.items() if v.get()]
        bloat = [b for b, v in self._bloat_vars.items() if v.get()]
        _, logs = export_profile(name, tweak_ids, svc, bloat)
        for r in logs:
            self._log_msg(r)
        messagebox.showinfo("Perfil", f"Perfil '{name}' exportado!")

    def _check_updates(self):
        def check():
            info = check_for_updates()
            if info.get("has_update"):
                return [f"[INFO] Nova versao: {info['latest']} (atual {info['current']})", f"URL: {info.get('url', '')}"]
            if info.get("error"):
                return [f"[INFO] Verificacao offline: {info['error']}"]
            return [f"[OK] Voce esta na versao mais recente: {info['current']}"]
        self._run_async(check)


def main():
    if not is_admin():
        if messagebox.askyesno(APP_NAME, "Executar como Administrador para funcionar em qualquer PC?"):
            run_as_admin()
            return
    app = CastroXOptimizerV3()
    app.mainloop()


if __name__ == "__main__":
    main()
