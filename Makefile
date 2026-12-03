.PHONY: help list validate validate-strict install install-dry uninstall status

HUB := ./bin/hub

help:
	@echo "agent-skills-hub commands:"
	@echo "  make list               List all skills, agents, and rules"
	@echo "  make validate           Run frontmatter, link, and budget checks"
	@echo "  make validate-strict    Fail on warnings as well as errors"
	@echo "  make install-dry        Preview global symlinks for Antigravity & Claude"
	@echo "  make install            Install globally (~/.gemini/config & ~/.claude)"
	@echo "  make uninstall          Remove managed global symlinks"
	@echo "  make status             Show current installation status"
	@echo ""
	@echo "Direct CLI examples:"
	@echo "  $(HUB) install --project /path/to/repo"
	@echo "  $(HUB) install --target claude --only skills"
	@echo "  $(HUB) new skill my-workflow"

list:
	$(HUB) list

validate:
	$(HUB) validate

validate-strict:
	$(HUB) validate --strict

install-dry:
	$(HUB) install --dry-run

install:
	$(HUB) install

uninstall:
	$(HUB) uninstall

status:
	$(HUB) status
