# Setting up Node for local document conversion

Read this only when `convert-docs` needs a local converter and the user has authorised setup. Node is one route, not a prerequisite for every conversion. If setup is blocked, return to an available browser, native document or page-image route; report a genuine access limit when none is available.

## Choose a supported, compatible version

1. Inspect the operating system, architecture and any existing Node installation (`node --version`, `npm --version`). On macOS, use `sw_vers -productVersion`.
2. Check the current Node release schedule and platform support at [nodejs.org](https://nodejs.org/en/about/previous-releases), then check the converter's current `engines` requirement in its package metadata or official documentation. Choose a supported LTS major that satisfies both. Do not hard-code which release is “current” or assume a higher version is compatible with an older operating system.
3. Reuse an existing supported installation that meets those requirements. Do not upgrade Node merely for another skill's possible future needs.
4. Explain any needed installation and its destination. Reuse approval already given; ask only if the proposed install exceeds it. Do not promise a fixed duration.

## Install using the existing toolchain

Prefer an existing version manager or package manager. Select the chosen major explicitly so an unversioned “latest LTS” command does not silently choose a different compatibility target.

For an existing nvm installation, load its documented shell setup and run:

```bash
nvm install <chosen-major>
node --version
npm --version
```

For an existing Homebrew installation, check that a versioned formula is available before using `brew install node@<chosen-major>`. Do not install Homebrew solely for this task. If no suitable manager exists, consult the current official installation instructions and choose a user-scoped route where supported. Inspect any installation script before executing it; do not change machine-wide settings or remove existing versions unnecessarily.

On Windows, use an existing manager or the official installer for the selected compatible version. A package labelled LTS may track a moving version: check what it will install first. If an administrator prompt or interactive installer requires the user, hand over that step and resume after they finish. Never ask for or enter their password.

After installation, refresh the current shell's environment using the installation's documented setup, then check the resolved executable and versions. Do not promise that every application will see the updated PATH without a restart.

## Verify and return to the task

Use a small representative document to confirm that the converter runs and produces readable Markdown. With a compatible Node installation, `npx -y @firecrawl/anydoc <input> -o <output>` downloads and runs a temporary cached package. A permanent global converter install is optional and needs to be within the user's approval.

If installation is denied by device policy, do not try to bypass it. State the limitation and use another available route. Do not promise the alternative will preserve everything until its output is inspected.

Report the installed version and any material compatibility limit. Do not append to the user's orientation file as an installation side effect. Return directly to the conversion they requested.
