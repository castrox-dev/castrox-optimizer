<h1 align="center">CASTROX Optimizer</h1>

<p align="center">
  Otimizador portátil para Windows 10/11, com backup completo e reversão de tudo o que ele altera.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/CustomTkinter-1F6FEB?style=flat-square" alt="CustomTkinter">
  <img src="https://img.shields.io/badge/Windows%2010%2F11-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/vers%C3%A3o-3.0.0-informational?style=flat-square" alt="Versão 3.0.0">
</p>

---

## Sobre

O CASTROX Optimizer reúne em um só programa as otimizações que normalmente são
feitas à mão no Windows: ajustes de registro, serviços, telemetria, inicialização,
limpeza e rede. Antes de aplicar qualquer coisa ele mostra um relatório do que vai
mudar, faz backup e, depois de aplicar, confere se cada ajuste foi realmente feito.

Roda como executável portátil: não precisa instalar Python no PC.

## Funcionalidades

- **Dashboard** com o hardware detectado (CPU, RAM, disco, Windows 10 ou 11) e um perfil sugerido.
- **Perfis**: Leve, Dev, Gamer, Notebook e Agressivo. Os perfis podem ser exportados e importados em JSON.
- **Modos**: Privacidade, Performance ou Completo.
- **Relatório antes de otimizar** e **verificação depois**, ajuste por ajuste.
- **Backup e reversão** de registro, serviços, arquivo hosts, tarefas agendadas, inicialização e firewall.
- **Privacidade**: desliga a telemetria e bloqueia os endereços dela no firewall e no hosts.
- **Limpeza** de arquivos temporários e **liberação de RAM** (standby list).
- **Rede**: troca de DNS, flush e reset de DNS/DHCP.
- **Bloatware**: remoção de apps pré-instalados pelo `winget`.
- **Manutenção**: SFC, DISM e CHKDSK com um clique.
- **Gerenciador de inicialização** e de processos.
- Página de **logs**, **verificação de atualizações** e cancelamento de operações longas.

## Como usar

1. Baixe a versão mais recente em **Releases**.
2. Execute `INICIAR-CASTROX.bat` (ou o `.exe`) **como Administrador**.
3. Confira o hardware e o perfil sugerido no Dashboard.
4. Escolha o modo e clique em **OTIMIZAR**. Leia o relatório antes de confirmar.
5. Reinicie o PC.

Os backups ficam em `C:\ProgramData\CASTROX-Backup\` e podem ser restaurados pelo próprio programa.

## Estrutura do código

```
main.py                  interface (CustomTkinter)
castrox/
  optimizer_engine.py    orquestra perfil, modo, relatório e aplicação
  registry_tweaks.py     ajustes de registro (com filtro Win10/Win11)
  services.py            serviços do Windows
  telemetry.py           remoção de telemetria
  firewall.py            regras de bloqueio
  backup.py              backup e restauração
  verify.py              verificação pós-aplicação
  hardware.py            detecção de hardware (psutil)
  cleanup.py, ram.py, network.py, bloatware.py, maintenance.py, startup_mgr.py ...
tests/test_core.py       testes (unittest)
```

## Rodar a partir do código

```bat
python -m venv venv
venv\Scripts\activate
pip install customtkinter psutil
python main.py
```

Testes:

```bat
python -m unittest discover tests
```

Gerar o executável: `BUILD.bat` (PyInstaller, usa `build.spec`). Instalador: `installer.iss` (Inno Setup).

## Aviso

O programa altera configurações do sistema. Use o backup e crie um ponto de
restauração antes de otimizar. Use por sua conta e risco.

## Autor

Feito por **Marcelo Castro** · [LinkedIn](https://www.linkedin.com/in/castrox1) · [GitHub](https://github.com/castrox-dev)
