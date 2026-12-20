#!/usr/bin/python
"""Reconcile the role's complete NGINX Basic Authentication files."""

import os
import stat
import tempfile
from pathlib import Path

from ansible.module_utils.basic import AnsibleModule, missing_required_lib

try:
    from passlib.apache import HtpasswdFile
    from passlib.hash import sha512_crypt
except ImportError:
    HtpasswdFile = sha512_crypt = None


class ConfigurationError(Exception):
    pass


def desired_users(entries):
    files = {}
    for entry in entries:
        basename = entry["basename"]
        if not isinstance(basename, str) or basename in ("", ".", "..") or "/" in basename:
            raise ConfigurationError("Invalid Basic Authentication filename")
        users = files.setdefault(basename + ".htpasswd", {})
        for credential in entry["credentials"]:
            if not isinstance(credential, dict):
                continue
            username = credential.get("username")
            if username is None:
                continue
            username = str(username)
            password = credential.get("password")
            if password is None:
                # A missing password never replaces a previous entry for this user.
                users.setdefault(username, None)
            else:
                users[username] = str(password)
    return files


def matching_rounds(password_hash, rounds):
    try:
        return sha512_crypt.from_string(password_hash).rounds == rounds
    except (ValueError, TypeError):
        return False


def new_content(original, users, rounds):
    htpasswd = HtpasswdFile.from_string(original, default_scheme="sha512_crypt")
    for username in htpasswd.users():
        if username not in users:
            htpasswd.delete(username)
    for username, password in users.items():
        existing = htpasswd.get_hash(username)
        compliant = existing is not None and matching_rounds(existing, rounds)
        if password is None:
            if existing is not None and not compliant:
                raise ConfigurationError("A configured user needs a password to migrate its Basic Authentication hash")
            continue
        if compliant and sha512_crypt.verify(password, existing):
            continue
        htpasswd.set_hash(username, sha512_crypt.using(rounds=rounds).hash(password))
    return htpasswd.to_string()


def write_atomic(path, content, worker_uid):
    fd, name = tempfile.mkstemp(prefix=".htpasswd-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(content)
            output.flush()
            os.fchown(output.fileno(), worker_uid, 0)
            os.fchmod(output.fileno(), 0o400)
            os.fsync(output.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def sync_directory(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def reconcile(directory, entries, worker_uid, rounds, check_mode=False):
    desired = desired_users(entries)
    updates = {}
    # Plan every file before modifying any, including validation and hashing.
    for name, users in desired.items():
        path = directory / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            info = None
        if info and not stat.S_ISREG(info.st_mode):
            raise ConfigurationError("Basic Authentication path is not a regular file")
        original = path.read_bytes() if info else b""
        content = new_content(original, users, rounds)
        if info is None and not content:
            continue
        if (
            info is None
            or content != original
            or (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) != (worker_uid, 0, 0o400)
        ):
            updates[path] = content

    obsolete = [
        path
        for path in directory.glob("*.htpasswd")
        if not path.name.startswith(".") and path.name not in desired and stat.S_ISREG(path.lstat().st_mode)
    ]
    if not check_mode and (updates or obsolete):
        for path, content in updates.items():
            write_atomic(path, content, worker_uid)
        for path in obsolete:
            path.unlink()
        sync_directory(directory)
    return bool(updates or obsolete)


def main():
    module = AnsibleModule(
        argument_spec={
            "directory": {"type": "path", "required": True},
            "entries": {"type": "list", "elements": "dict", "required": True, "no_log": True},
            "worker_uid": {"type": "int", "required": True},
            "rounds": {"type": "int", "required": True},
        },
        supports_check_mode=True,
    )
    if HtpasswdFile is None:
        module.fail_json(msg=missing_required_lib("passlib"))
    params = module.params
    if not 1000 <= params["rounds"] <= 999999999:
        module.fail_json(msg="Invalid SHA-512 crypt rounds")
    try:
        changed = reconcile(
            Path(params["directory"]),
            params["entries"],
            params["worker_uid"],
            params["rounds"],
            module.check_mode,
        )
    except ConfigurationError as exc:
        module.fail_json(msg=str(exc))
    except (OSError, ValueError, TypeError, KeyError):
        # Parser and hashing errors can include the credential or its hash.
        module.fail_json(msg="Unable to reconcile Basic Authentication files")
    module.exit_json(changed=changed)


if __name__ == "__main__":
    main()
