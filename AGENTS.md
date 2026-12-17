# AGENTS

## Purpose

- Provide clear, repo-specific instructions for autonomous agents working in this repository.

## General Guidelines

- Be concise and explain coding steps briefly when making code changes; include code snippets where relevant.
- For non-trivial edits, provide a short plan. For small, low-risk edits, implement and include a one-line summary.
- Focus on a single conceptual change at a time when public APIs or multiple modules are affected.
- Maintain project style and Python 3.12+ compatibility. Target latest Home Assistant core.
- If deviating from these guidelines, explicitly state which guideline is deviated from and why.

## Project Context

- This project replaces an OpenMQTTGateway device with an ESPHome build using `rtl_433_ESP`.
- The current firmware profile is `rtl433-esphome-heltec-lora-32-v2.yaml`.
- The local custom component is in `components/rtl433_native/`.
- Tests live in `tests/`.

## Agent permissions and venv policy

- Agents may create and use a repository-local venv at `./.venv` and should reference `./.venv/bin/python` when running commands.
- Installing packages from repo manifests (e.g., `requirements-dev.txt`, `pyproject.toml`) into `./.venv` is allowed for running tests or local tooling.

## Coding standards

- Add typing annotations to all functions and classes (including return types).
- Add or update docstrings for all files, classes and methods, including private methods and nested methods. Method docstrings must follow the Google Style.
- Do not use `cast` or `assert` in the main code. They are ok in tests.
- Preserve existing comments and keep imports at the top of files.
- Follow existing repository style; run `./scripts/lint`.

## Local tooling note

- Use the repo's `prek`, and `pytest` commands inside `./.venv`. You must always run these inside `./.venv`.
- By default, run the full pytest suite. If running targeted tests, explain why.
- Use `./scripts/build` for ESPHome firmware builds. It runs config validation
  and compiles with `PLATFORMIO_BUILD_JOBS=1`.
- Before running `./scripts/build`, verify that config validation targets the
  intended `rtl433_native` source. The default firmware profile
  (`rtl433-esphome-heltec-lora-32-v2.yaml`) may resolve the component from a
  published external ref instead of the local working tree. Do not start the
  PlatformIO compile gate until the config points at the intended local
  component or branch, especially when the known
  `~/.platformio/platforms.lock` permission issue is likely.
- The default profile uses `toolchain: esp-idf`, which generates no
  `platformio.ini`. The preflight steps below apply only to profiles that still
  use `toolchain: platformio`.
- Use `./scripts/build --preflight` when the generated PlatformIO platform cache
  may need repair before compiling.
- Before OTA upload, run `./scripts/esphome-preflight` if Python, ESPHome, or
  PlatformIO platform versions changed, or if a stale `espressif32@src-*`
  platform cache may exist. Add `--update-global` only when you intentionally
  want to refresh PlatformIO Core/global packages.

## Error handling & logging

- Catch specific exceptions (do not catch Exception directly).
- Add robust error handling and clear debug/info logs.
- If tests fail due to missing dev dependencies, either install them into `./.venv` (if allowed) or report exact `pip install` commands.

## Testing

- Use `pytest`.
- Add typed, well-documented tests in `tests/` and use fixtures in `conftest.py`.
- One test module per integration source file; achieve high coverage (target >= 80%).
- Parameterize tests when appropriate; avoid duplicate test functions.

## PR & branch behavior

- Create branches or PRs only when explicitly requested. Do not open PRs autonomously.
- All PR titles must use a Conventional Commit prefix, such as `feat:`, `fix:`,
  `deps:`, or `chore:`. Use the types allowed by the PR title lint workflow.

## Network access

- Run read-only lookups that inform the task without asking: GitHub, ESPHome and rtl_433 docs and source, and PyPI.
- Ask first for package installs beyond the repo manifests and for any write to an external service that this file does not already authorize.

## CI/CD

- Use GitHub Actions for CI/CD where applicable.

## Conventions for changes and documentation

- When editing code, prefer fixing root causes over surface patches.
- Keep changes minimal and consistent with the codebase style.
- Add tests for any changed behavior and update documentation if needed.
