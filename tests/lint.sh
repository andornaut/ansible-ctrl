#!/usr/bin/env bash
# The checks CI gates on. `make lint` and `make test` run them in containers, locally and in CI,
# through tests/container/check and tests/container/markdown. requirements.yml pins no galaxy
# collection, so two runs can differ there.
# The argument selects one check; `static` leaves out identity and dispatch.
#
# Usage: tests/lint.sh [static|ansible-lint|config|shell|python|identity|dispatch|markdown|format]   (default: all)
set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

# The venv holding requirements-dev.txt. tests/container/check builds it and links it here; a run
# outside the container builds it on first use.
readonly VENV=.ansible/lint-venv
# The requirements-dev.txt the venv was last installed from. A venv keeps whatever it was
# built with, so a pin bumped since reinstalls it; an unchanged file skips pip altogether.
readonly VENV_STAMP=${VENV}/requirements-dev.txt

# The directory every tool from requirements-dev.txt is run out of, ansible-config and
# ShellCheck included. Never bare names off PATH, where the distro's or pipx's version is not
# the pinned one. With CI set, the caller has installed requirements-dev.txt on PATH; the
# containers leave CI unset and use the venv.
#
# Sets LINT_BIN_DIR rather than printing it, so the checks that need it resolve once.
LINT_BIN_DIR=""
require_lint_bin_dir() {
    local bin
    [[ -n ${LINT_BIN_DIR} ]] && return 0
    if [[ -n ${CI:-} ]]; then
        bin=$(command -v ansible-lint) || {
            echo "CI is set but ansible-lint is not on PATH: pip install -r requirements-dev.txt" >&2
            return 1
        }
        LINT_BIN_DIR=$(dirname "${bin}")
        return 0
    fi
    [[ -x ${VENV}/bin/pip ]] || python3 -m venv "${VENV}" || return 1
    if ! cmp -s requirements-dev.txt "${VENV_STAMP}"; then
        "${VENV}/bin/pip" install --quiet -r requirements-dev.txt || return 1
        cp requirements-dev.txt "${VENV_STAMP}" || return 1
    fi
    LINT_BIN_DIR=${VENV}/bin
}

check_ansible_lint() {
    require_lint_bin_dir || return 1
    "${LINT_BIN_DIR}/ansible-lint"
}

# An ini key ansible does not recognize is ignored in every other run, so a setting reads as
# made and is not. -t all covers the plugin options too, which is where the keys that do not
# match their option name live.
#
# Named for what it validates rather than syntax: ansible-lint runs a --syntax-check itself
# on every playbook it finds, which is all of them, so a second pass here would reject
# nothing the first does not.
check_config() {
    require_lint_bin_dir || return 1
    "${LINT_BIN_DIR}/ansible-config" validate -t all
}

# Found by shebang rather than an enumerated list, so a new script needs no edit here. Line
# 1 only, so a #! deeper in another file is not mistaken for one. Every file git would
# commit rather than roles/ alone, on the same reasoning as check_python: a script added
# elsewhere, this one included, is covered without anyone remembering to add it. Untracked
# ones as well, so a new script fails here before it is added rather than only under CI.
# Not ignored ones, because ansible-galaxy installs collections into .ansible/, and
# third-party shell is not this repository's to lint.
#
# ShellCheck cannot parse Jinja2, so templates are rendered to a temporary copy first, named
# by flattened repo-relative path so a shared basename cannot overwrite. Everything else is
# checked where it lies, so the path ShellCheck reports is the one to go and edit.
#
# From requirements-dev.txt rather than PATH, whose ShellCheck version no commit here names.
check_shell() {
    local dir src first dest status
    local -a targets=()
    require_lint_bin_dir || return 1
    dir=$(mktemp -d) || return 1

    while IFS= read -r -d '' src; do
        [[ -f ${src} ]] || continue
        IFS= read -r first <"${src}" || true
        grep -qE '^#!.*\b(bash|sh)\b' <<<"${first}" || continue
        if [[ ${src} == */templates/* ]]; then
            dest="${dir}/${src//\//_}"
            dest="${dest%.j2}.sh"
            sed -E -e 's/\{\{[^}]*\}\}/PLACEHOLDER/g' -e 's/\{%[^%]*%\}//g' "${src}" >"${dest}"
            targets+=("${dest}")
        else
            targets+=("${src}")
        fi
    done < <(git ls-files -z --cached --others --exclude-standard)

    "${LINT_BIN_DIR}/shellcheck" -x -P SCRIPTDIR "${targets[@]}"
    status=$?
    rm -rf "${dir}"
    return "${status}"
}

# The whole tree rather than a list of paths, so a script added outside roles/ is covered
# without an edit here. ruff reads its own excludes.
#
# A shebang-only script would need naming here, ruff discovering Python by extension; there
# are none today, and the roles copy every .py verbatim with no task parsing it, so without
# this a mistake ships and surfaces only when one is run.
check_python() {
    local status=0
    require_lint_bin_dir || return 1
    echo "== ruff check =="
    "${LINT_BIN_DIR}/ruff" check . || status=1
    echo "== ruff format =="
    "${LINT_BIN_DIR}/ruff" format --check . || status=1
    return "${status}"
}

# Every task names the account it runs as, or is listed as not having been given one yet.
# ansible-lint pairs become_user with become; it has nothing to say about a task that
# declares neither, which is the case that reads differently on a local connection.
#
# identity.py needs PyYAML, which requirements-dev.txt installs beside ansible-core, so the
# venv's python runs it. With CI set, the tools on PATH may sit beside no python, so the
# fallback is python3, checked for PyYAML first.
#
# The unit tests run first and the scan runs whatever they say, on the same reasoning as
# main(): one run should name everything that needs fixing. They include branches this
# repository's own shape never reaches, so an edit to one of those is red here rather than
# green on both. stdlib unittest, so there is nothing to pin for it.
check_identity() {
    local python=python3 status=0
    require_lint_bin_dir || return 1
    [[ -x ${LINT_BIN_DIR}/python ]] && python="${LINT_BIN_DIR}/python"
    if ! "${python}" -c 'import yaml' >/dev/null 2>&1; then
        echo "${python} has no PyYAML: pip install -r requirements-dev.txt" >&2
        return 1
    fi
    echo "== identity.py =="
    "${python}" -m unittest discover -s tests -p test_identity.py || status=1
    echo "== roles, handlers and playbooks =="
    "${python}" tests/identity.py || status=1
    return "${status}"
}

# Every tests/test_*.py, found by name so a new test file needs no edit here. They cover
# logic no lint run exercises: bin/playbook.py's argument forwarding, re-entries, preflight and
# --ask-become-pass decision, and the pure functions of the scripts the roles copy to hosts.
# stdlib unittest under the python3 on PATH, which needs the packages requirements-dev.txt
# installs: some tests import ansible, cryptography, Jinja2 or PyYAML, and others skip without
# tomlkit or PyYAML. test_identity.py is left to check_identity.
check_dispatch() {
    local test
    local -a modules=()
    for test in tests/test_*.py; do
        [[ ${test} == tests/test_identity.py ]] && continue
        test=${test#tests/}
        modules+=("${test%.py}")
    done
    PYTHONPATH=tests python3 -m unittest "${modules[@]}"
}

# The Node tools are pinned by package-lock.json and run out of node_modules/, which
# tests/container/markdown installs, and a run outside the container installs on first use.
# Never a bare `npx <tool>`: that fetches whatever version is current when nothing is
# installed, so the local run would gate on a version no commit here names.
require_node_modules() {
    if ! command -v npm >/dev/null 2>&1; then
        echo "npm not found on PATH" >&2
        return 1
    fi
    # npm ci, not install: the lockfile is the pin, and it rebuilds the tree
    # from it rather than resolving a new one beside it. npm writes
    # node_modules/.package-lock.json on every install, so a lockfile newer than
    # it names versions the installed tree does not have.
    if [[ ! -d node_modules/.bin || package-lock.json -nt node_modules/.package-lock.json ]]; then
        npm ci --silent || return 1
    fi
}

# Passing no arguments leaves the file list to .markdownlint-cli2.yaml, so this and a
# hand-run markdownlint-cli2 read one list.
check_markdown() {
    require_node_modules || return 1
    node_modules/.bin/markdownlint-cli2
}

# The commit hook formats staged files only, and can be skipped. .prettierignore and
# .gitignore decide what is left out.
check_format() {
    require_node_modules || return 1
    node_modules/.bin/prettier --check .
}

main() {
    local checks check result status=0

    case "${1:-all}" in
    all) checks=(ansible-lint config shell python identity dispatch markdown format) ;;
    static) checks=(ansible-lint config shell python markdown format) ;;
    ansible-lint | config | shell | python | identity | dispatch | markdown | format) checks=("$1") ;;
    *)
        echo "usage: ${0} [static|ansible-lint|config|shell|python|identity|dispatch|markdown|format]" >&2
        return 2
        ;;
    esac

    for check in "${checks[@]}"; do
        echo "===== ${check} ====="
        "check_${check//-/_}"
        result=$?
        # Every check runs even after one fails: stopping at the first hides how
        # much else is broken, and one run should name everything that needs fixing.
        if ((result == 0)); then
            echo "----- ${check}: ok"
        else
            echo "----- ${check}: FAILED"
            status=1
        fi
    done
    return "${status}"
}

main "$@"
