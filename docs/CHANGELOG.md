# CHANGELOG

## 0.9.9

- perf: import simpleconf lazily; defer diot/panpath to load time (import ~350x faster) (#6)
- test: property tests for historical bug fixes (#7)
- test: implicit invariants audit: proofs, argued-only invariants and minimized counterexamples (#5)

## 0.9.8

- deps: allow panpath 0.5.x by widening the upper bound (#4)

## 0.9.7

- chore: update rtoml dependency constraints for Python version compatibility on Linux
- chore: bump diot to 0.3.6
- docs: add logo

## 0.9.6

- feat: add support for default values in environment variable resolution

## 0.9.5

- fix: fix error for _read_first_lines when file name is too long
- docs: update README to include installation instructions for loadenv directive

## 0.9.4

- test: skip loadenv directive test on non-Linux platforms
- feat: add support for loadenv directive to inject environment variables from .env files
- chore: bump up dependencies
- chore: update rtoml version constraint for linux compatibility

## 0.9.3

- style: handle bytes content and ensure safe casting in loaders
- chore: migrate from Poetry to Hatch for build system and dependency management

## 0.9.2

- feat: add Makefile for version management and changelog updates
- feat: implement loader directive detection for config files
- fix: add __all__ declaration for public API in __init__.py
- chore: update diot to 0.3.3 (implement #2)

