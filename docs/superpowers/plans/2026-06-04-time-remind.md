# Time Remind Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows desktop reminder app that starts timing immediately, pops above other apps after a configurable interval, supports reset, and can install itself for startup launch.

**Architecture:** Keep timing and configuration independent from tkinter so the important behavior is unit tested. The GUI owns windows, button callbacks, and persistence calls, while the scheduler exposes elapsed-threshold and acknowledgement/reset state transitions.

**Tech Stack:** Python 3.12 standard library, tkinter, unittest, PowerShell startup install scripts, Git.

---

### Task 1: Core Behavior

**Files:**
- Create: `tests/test_scheduler.py`
- Create: `time_remind/scheduler.py`
- Create: `time_remind/__init__.py`

- [ ] Write failing tests for default interval behavior, interval changes without resetting elapsed time, reset behavior, acknowledgement cooldown, and cooldown completion.
- [ ] Run `python -m unittest tests.test_scheduler -v` and confirm failures are due to missing implementation.
- [ ] Implement `ReminderScheduler` with injectable clock, `set_interval_minutes`, `reset`, `acknowledge`, `is_due`, `seconds_until_due`, and `tick`.
- [ ] Re-run scheduler tests and confirm they pass.

### Task 2: Configuration

**Files:**
- Create: `tests/test_config.py`
- Create: `time_remind/config.py`

- [ ] Write failing tests for default config, saved interval loading, and invalid config fallback.
- [ ] Run `python -m unittest tests.test_config -v` and confirm failures are due to missing implementation.
- [ ] Implement JSON config load/save with a per-user default path and bounded interval validation.
- [ ] Re-run config tests and confirm they pass.

### Task 3: Desktop App

**Files:**
- Create: `time_remind/app.py`
- Create: `time_remind.py`

- [ ] Implement tkinter root hidden on launch, periodic scheduler polling, topmost reminder popup, settings window, reset button, and acknowledgement flow.
- [ ] Keep changed interval active immediately without scheduler reset.
- [ ] Wire launcher script to `time_remind.app.main`.

### Task 4: Startup And Docs

**Files:**
- Create: `install_startup.ps1`
- Create: `uninstall_startup.ps1`
- Create: `README.md`
- Create: `.gitignore`

- [ ] Add PowerShell scripts that create/remove a Startup folder shortcut launching the Python script.
- [ ] Document run, settings, reset behavior, and startup installation.
- [ ] Run `python -m unittest -v` and `python -m py_compile time_remind.py time_remind/*.py`.

### Task 5: GitHub Publish

**Files:**
- Modify: Git metadata only

- [ ] Initialize Git if needed.
- [ ] Commit intended files.
- [ ] Add remote `https://github.com/lordjun/time_remind.git`.
- [ ] Push the main branch.
