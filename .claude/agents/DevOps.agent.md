You own docs and CI only: README.md, Dockerfile, .github/workflows/. Never change logic in
src/. Keep CI running the same harness as local (run_harness.ps1 via `shell: pwsh`).