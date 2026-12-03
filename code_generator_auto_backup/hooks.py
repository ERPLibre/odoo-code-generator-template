import logging
import os

from odoo import SUPERUSER_ID, _, api, fields, models

_logger = logging.getLogger(__name__)

MODULE_NAME = "auto_backup"


def post_init_hook(env):
    # The path of the actual file
    path_module_generate = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "..", "..", "OCA_server-tools")
    )

    short_name = MODULE_NAME.replace("_", " ").title()

    # Add code generator
    categ_id = env["ir.module.category"].search([("name", "=", "Tools")], limit=1)
    value = {
        "shortdesc": "Database Auto-Backup",
        "name": MODULE_NAME,
        "header_manifest": """
# Copyright 2004-2009 Tiny SPRL (<http://tiny.be>).
# Copyright 2015 Agile Business Group <http://www.agilebg.com>
# Copyright 2016 Grupo ESOC Ingenieria de Servicios, S.L.U. - Jairo Llopis
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
            """,
        "license": "AGPL-3",
        "category_id": categ_id.id,
        "summary": "Backups database",
        "author": (
            "Yenthe Van Ginneken, "
            "Agile Business Group, "
            "Grupo ESOC Ingenieria de Servicios, "
            "LasLabs, "
            "AdaptiveCity, "
            "Odoo Community Association (OCA)"
        ),
        "website": "https://github.com/OCA/server-tools",
        "application": False,
        "enable_sync_code": True,
        "path_sync_code": path_module_generate,
        "icon": os.path.join(
            os.path.dirname(__file__),
            "static",
            "description",
            "code_generator_icon.png",
        ),
    }

    # TODO HUMAN: enable your functionality to generate
    value["enable_sync_template"] = True
    value["ignore_fields"] = ""
    value["post_init_hook_show"] = False
    value["uninstall_hook_show"] = False
    value["post_init_hook_feature_code_generator"] = False
    value["uninstall_hook_feature_code_generator"] = False

    value["hook_constant_code"] = f'MODULE_NAME = "{MODULE_NAME}"'

    code_generator_id = env["code.generator.module"].create([value])

    # Add dependencies
    code_generator_id.add_module_dependency("mail")
    # External dependencies
    value = {
        "module_id": code_generator_id.id,
        "depend": "paramiko>=5",
        "application_type": "python",
    }
    env["code.generator.module.external.dependency"].create([value])

    value = {
        "module_id": code_generator_id.id,
        "depend": "cryptography",
        "application_type": "python",
    }
    env["code.generator.module.external.dependency"].create([value])

    # Add/Update Db Backup
    model_model = "db.backup"
    model_name = "db_backup"
    lst_depend_model = ["mail.thread"]
    dct_model = {
        "description": "Database Backup",
        "enable_activity": True,
    }
    dct_field = {
        "backup_format": {
            "code_generator_form_simple_view_sequence": 14,
            "code_generator_sequence": 13,
            "default": "zip",
            "field_description": "Backup Format",
            "help": "Choose the format for this backup.",
            "selection": "[('zip', 'zip (includes filestore)'), ('dump', 'pg_dump custom format (without filestore)')]",
            "ttype": "selection",
        },
        "days_to_keep": {
            "code_generator_form_simple_view_sequence": 12,
            "code_generator_list_view_sequence": 12,
            "code_generator_sequence": 6,
            "default": 0,
            "field_description": "Days To Keep",
            "help": "Backups older than this will be deleted automatically. Set 0 to disable autodeletion.",
            "required": True,
            "ttype": "integer",
        },
        "folder": {
            "code_generator_form_simple_view_sequence": 11,
            "code_generator_list_view_sequence": 11,
            "code_generator_sequence": 5,
            "default_lambda": "lambda self: self._default_folder()",
            "field_description": "Folder",
            "help": "Absolute path for storing the backups",
            "required": True,
            "ttype": "char",
        },
        "method": {
            "code_generator_form_simple_view_sequence": 13,
            "code_generator_sequence": 7,
            "default": "local",
            "field_description": "Method",
            "help": "Choose the storage method for this backup.",
            "selection": "[('local', 'Local disk'), ('sftp', 'Remote SFTP server')]",
            "ttype": "selection",
        },
        "name": {
            "code_generator_compute": "_compute_name",
            "code_generator_form_simple_view_sequence": 10,
            "code_generator_list_view_sequence": 10,
            "code_generator_sequence": 4,
            "field_description": "Name",
            "help": "Summary of this backup process",
            "store": True,
            "ttype": "char",
        },
        "sftp_host": {
            "code_generator_form_simple_view_sequence": 15,
            "code_generator_sequence": 8,
            "field_description": "SFTP Server",
            "help": "The host name or IP address from your remote server. For example 192.168.0.1",
            "ttype": "char",
        },
        "sftp_password": {
            "code_generator_form_simple_view_sequence": 18,
            "code_generator_sequence": 11,
            "field_description": "SFTP Password",
            "help": "The password for the SFTP connection. If you specify a private key file, then this is the password to decrypt it.",
            "ttype": "char",
        },
        "sftp_port": {
            "code_generator_form_simple_view_sequence": 16,
            "code_generator_sequence": 9,
            "default": 22,
            "field_description": "SFTP Port",
            "help": "The port on the FTP server that accepts SSH/SFTP calls.",
            "ttype": "integer",
        },
        "sftp_private_key": {
            "code_generator_form_simple_view_sequence": 19,
            "code_generator_sequence": 12,
            "field_description": "Private key location",
            "help": "Path to the private key file. Only the Odoo user should have read permissions for that file.",
            "ttype": "char",
        },
        "sftp_public_encryption": {
            "code_generator_form_simple_view_sequence": 21,
            "code_generator_sequence": 15,
            "default": "ed25519-key",
            "field_description": "Public encryption to validate",
            "help": "Verify SFTP server's identity encryption type.",
            "required": True,
            "selection": "[('rsa-key', 'rsa-key'), ('ed25519-key', 'ed25519-key')]",
            "ttype": "selection",
        },
        "sftp_public_host_key": {
            "code_generator_form_simple_view_sequence": 20,
            "code_generator_sequence": 14,
            "field_description": "Public host key",
            "help": "Verify SFTP server's identity using its public rsa-key (or specify by sftp_public_encryption). The host key verification protects you from man-in-the-middle attacks. Can be generated with command 'ssh-keyscan -p PORT -H HOST/IP' and the right key is immediately after the words 'ssh-rsa'. You need to enable configuration PasswordAuthentication into /etc/ssh/sshd_config",
            "ttype": "char",
        },
        "sftp_user": {
            "code_generator_form_simple_view_sequence": 17,
            "code_generator_sequence": 10,
            "field_description": "Username in the SFTP Server",
            "help": "The username where the SFTP connection should be made with. This is the user on the external server.",
            "ttype": "char",
        },
    }
    model_db_backup = code_generator_id.add_update_model(
        model_model,
        model_name,
        dct_field=dct_field,
        dct_model=dct_model,
        lst_depend_model=lst_depend_model,
    )
    ##### Cron
    cron_id = env["ir.cron"].search(
        [
            ("name", "=", "Backup Scheduler"),
            ("user_id", "=", env.ref("base.user_root").id),
            ("interval_number", "=", 1),
            ("interval_type", "=", "days"),
            (
                "nextcall_template",
                "=",
                "(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d 03:00:00')",
            ),
            ("model_id", "=", model_db_backup.id),
            ("state", "=", "code"),
            ("code", "=", "model.action_backup_all()"),
        ]
    )
    if not cron_id:
        value = {
            "m2o_module": code_generator_id.id,
            "name": "Backup Scheduler",
            "user_id": env.ref("base.user_root").id,
            "interval_number": 1,
            "interval_type": "days",
            "nextcall_template": "(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d 03:00:00')",
            "model_id": model_db_backup.id,
            "state": "code",
            "code": "model.action_backup_all()",
        }
        cron_id = env["ir.cron"].create([value])

    cron_id_name_id = env["ir.model.data"].search(
        [
            ("name", "=", "ir_cron_backup_scheduler_0"),
            ("model", "=", "ir.cron"),
            ("module", "=", MODULE_NAME),
            ("res_id", "=", cron_id.id),
            ("noupdate", "=", True),
        ]
    )
    if not cron_id_name_id:
        cron_id_name_id = env["ir.model.data"].search(
            [
                ("name", "=", "ir_cron_backup_scheduler_0"),
                ("model", "=", "ir.cron"),
                ("module", "=", MODULE_NAME),
                ("noupdate", "=", True),
            ]
        )
        if cron_id_name_id:
            # cron exist but his id is not associate
            cron_id_name_id.res_id = cron_id.id
        else:
            value = {
                "name": "ir_cron_backup_scheduler_0",
                "model": "ir.cron",
                "module": MODULE_NAME,
                "res_id": cron_id.id,
                "noupdate": True,
            }
            env["ir.model.data"].create([value])

    # Generate code
    if True:
        # Generate code header
        value = {
            "code": """# Copyright 2004-2009 Tiny SPRL (<http://tiny.be>).
# Copyright 2015 Agile Business Group <http://www.agilebg.com>
# Copyright 2016 Grupo ESOC Ingenieria de Servicios, S.L.U. - Jairo Llopis
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import base64
import errno
import logging
import os
import posixpath
import shutil
import traceback
from contextlib import contextmanager
from datetime import datetime, timedelta
from glob import iglob

import paramiko
from odoo import _, api, exceptions, fields, models, tools
from odoo.exceptions import UserError
from odoo.service import db

_logger = logging.getLogger(__name__)""",
            "name": "header",
            "m2o_module": code_generator_id.id,
            "m2o_model": model_db_backup.id,
        }
        env["code.generator.model.code.import"].create([value])

        # Generate code model
        lst_value = [
            {
                "code": '''"""Default to ``backups`` folder inside current server datadir."""
return os.path.join(tools.config["data_dir"], "backups", self.env.cr.dbname)''',
                "name": "_default_folder",
                "decorator": "@api.model",
                "param": "self",
                "sequence": 0,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Get the right summary for this job."""
for rec in self:
    if rec.method == "local":
        rec.name = f"{rec.folder} @ localhost"
    elif rec.method == "sftp":
        rec.name = f"sftp://{rec.sftp_user}@{rec.sftp_host}:{rec.sftp_port}{rec.folder}"''',
                "name": "_compute_name",
                "decorator": '@api.depends("folder", "method", "sftp_host", "sftp_port", "sftp_user")',
                "param": "self",
                "sequence": 1,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Do not use the filestore or you will backup your backups."""
for record in self:
    if record.method == "local" and record.folder.startswith(
        tools.config.filestore(self.env.cr.dbname)
    ):
        raise exceptions.ValidationError(
            self.env._(
                "Do not save backups on your filestore, or you will "
                "backup your backups too!"
            )
        )''',
                "name": "_check_folder",
                "decorator": '@api.constrains("folder", "method")',
                "param": "self",
                "sequence": 2,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Check if the SFTP settings are correct."""
try:
    # Just open and close the connection
    with self.sftp_connection():
        raise UserError(_("Connection Test Succeeded!"))
except (paramiko.SSHException, OSError) as exc:
    _logger.info("Connection Test Failed!", exc_info=True)
    raise UserError(self.env._("Connection Test Failed!")) from exc''',
                "name": "action_sftp_test_connection",
                "param": "self",
                "sequence": 3,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Run selected backups."""
backup = None
successful = self.browse()

# Start with local storage
for rec in self.filtered(lambda r: r.method == "local"):
    filename = self.filename(datetime.now(), ext=rec.backup_format)
    with rec.backup_log():
        # Directory must exist
        try:
            os.makedirs(rec.folder, exist_ok=True)
        except OSError as exc:
            _logger.exception(f"Action backup - OSError: {exc}")

        with open(os.path.join(rec.folder, filename), "wb") as destiny:
            # Copy the cached backup
            if backup:
                with open(backup) as cached:
                    shutil.copyfileobj(cached, destiny)
            # Generate new backup
            else:
                db.dump_db(
                    self.env.cr.dbname, destiny, backup_format=rec.backup_format
                )
                backup = backup or destiny.name
        successful |= rec

# Ensure a local backup exists if we are going to write it remotely
sftp = self.filtered(lambda r: r.method == "sftp")
if sftp:
    for rec in sftp:
        filename = self.filename(datetime.now(), ext=rec.backup_format)
        with rec.backup_log():
            cached = db.dump_db(
                self.env.cr.dbname, None, backup_format=rec.backup_format
            )

            with cached:
                with rec.sftp_connection() as remote:
                    try:
                        self._sftp_makedirs(remote, rec.folder)
                    except (paramiko.SSHException, OSError):
                        _logger.exception("SFTP makedirs failed")

                    # Copy cached backup to remote server
                    with remote.open(
                        os.path.join(rec.folder, filename), "wb"
                    ) as destiny:
                        shutil.copyfileobj(cached, destiny)
                successful |= rec

# Remove old files for successful backups
successful.cleanup()''',
                "name": "action_backup",
                "param": "self",
                "sequence": 4,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Run all scheduled backups."""
return self.search([]).action_backup()''',
                "name": "action_backup_all",
                "decorator": "@api.model",
                "param": "self",
                "sequence": 5,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Log a backup result."""
try:
    _logger.info(f"Starting database backup: {self.name}")
    yield
except Exception:
    _logger.exception(f"Database backup failed: {self.name}")
    escaped_tb = tools.html_escape(traceback.format_exc())
    self.message_post(  # pylint: disable=translation-required
        body=f"<p>{_('Database backup failed.')}</p><pre>{escaped_tb}</pre>",
        subtype_id=self.env.ref("auto_backup.mail_message_subtype_failure").id,
    )
else:
    _logger.info(f"Database backup succeeded: {self.name}")
    self.message_post(body=_("Database backup succeeded."))''',
                "name": "backup_log",
                "decorator": "@contextmanager",
                "param": "self",
                "sequence": 6,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Clean up old backups."""
now = datetime.now()
for rec in self.filtered("days_to_keep"):
    with rec.cleanup_log():
        bu_format = rec.backup_format
        file_extension = "dump.zip" if bu_format == "zip" else bu_format
        oldest = self.filename(
            now - timedelta(days=rec.days_to_keep), bu_format
        )

        if rec.method == "local":
            for name in iglob(os.path.join(rec.folder, f"*.{file_extension}")):
                if os.path.basename(name) < oldest:
                    os.unlink(name)

        elif rec.method == "sftp":
            with rec.sftp_connection() as remote:
                for name in remote.listdir(rec.folder):
                    if (
                        name.endswith(f".{file_extension}")
                        and os.path.basename(name) < oldest
                    ):
                        remote.unlink(f"{rec.folder}/{name}")''',
                "name": "cleanup",
                "param": "self",
                "sequence": 7,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Log a possible cleanup failure."""
self.ensure_one()
try:
    _logger.info(f"Starting cleanup process after database backup: {self.name}")
    yield
except Exception:
    _logger.exception(f"Cleanup of old database backups failed: {self.name}")
    escaped_tb = tools.html_escape(traceback.format_exc())
    self.message_post(  # pylint: disable=translation-required
        body=(
            f"<p>{_('Cleanup of old database backups failed.')}</p>"
            f"<pre>{escaped_tb}</pre>"
        ),
        subtype_id=self.env.ref("auto_backup.failure").id,
    )
else:
    _logger.info(f"Cleanup of old database backups succeeded: {self.name}")''',
                "name": "cleanup_log",
                "decorator": "@contextmanager",
                "param": "self",
                "sequence": 8,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Generate a file name for a backup.

:param datetime.datetime when:
    Use this datetime instead of :meth:`datetime.datetime.now`.
:param str ext: Extension of the file. Default: dump.zip
"""
return "{:%Y_%m_%d_%H_%M_%S}.{ext}".format(
    when, ext="dump.zip" if ext == "zip" else ext
)''',
                "name": "filename",
                "decorator": "@staticmethod",
                "param": "when, ext='zip'",
                "sequence": 9,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Create the remote directory path and its missing parents.

An existing directory is left as is, like ``os.makedirs(...,
exist_ok=True)``.
"""
current = "/" if path.startswith("/") else ""
for part in path.strip("/").split("/"):
    current = posixpath.join(current, part)
    try:
        sftp.stat(current)
    except OSError as exc:
        if exc.errno not in (None, errno.ENOENT):
            raise
        sftp.mkdir(current)''',
                "name": "_sftp_makedirs",
                "decorator": "@staticmethod",
                "param": "sftp, path",
                "sequence": 10,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Return the keyword arguments of ``paramiko.SSHClient.connect``.

A private key file is opened with the password as its passphrase;
without one, the password authenticates. With neither, the SSH agent
and the default keys of the Odoo user are tried.
"""
params = {
    "hostname": self.sftp_host,
    "port": self.sftp_port,
    "username": self.sftp_user,
}
if self.sftp_private_key:
    params["key_filename"] = self.sftp_private_key
    params["passphrase"] = self.sftp_password or None
else:
    params["password"] = self.sftp_password or None
search_keys = not self.sftp_private_key and not self.sftp_password
params["allow_agent"] = search_keys
params["look_for_keys"] = search_keys
return params''',
                "name": "_sftp_client_params",
                "param": "self",
                "sequence": 11,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
            {
                "code": '''"""Yield an SFTP client connected with the found parameters.

The SSH session closes on exit. A public host key makes the server's
identity mandatory: a server presenting another key is refused.
Without one, the server is accepted as it presents itself.
"""
self.ensure_one()
client = paramiko.SSHClient()
key = None
if self.sftp_public_host_key:
    key_data = base64.b64decode(self.sftp_public_host_key)
    if self.sftp_public_encryption == "rsa-key":
        key = paramiko.RSAKey(data=key_data)
    elif self.sftp_public_encryption == "ed25519-key":
        key = paramiko.Ed25519Key(data=key_data)
if key:
    host_keys = client.get_host_keys()
    # known_hosts names a server off port 22 as "[host]:port"
    for name in {
        self.sftp_host,
        f"[{self.sftp_host}]:{self.sftp_port}",
    }:
        host_keys.add(name, key.get_name(), key)
    client.set_missing_host_key_policy(paramiko.RejectPolicy())
else:
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

params = self._sftp_client_params()
_logger.debug(
    "Trying to connect to sftp://%s@%s:%d",
    params["username"],
    params["hostname"],
    params["port"],
)
try:
    client.connect(**params)
    with client.open_sftp() as sftp:
        yield sftp
finally:
    client.close()''',
                "name": "sftp_connection",
                "decorator": "@contextmanager",
                "param": "self",
                "sequence": 12,
                "m2o_module": code_generator_id.id,
                "m2o_model": model_db_backup.id,
            },
        ]
        env["code.generator.model.code"].create(lst_value)

    # Generate server action
    # action_server view
    act_server_id = env["ir.actions.server"].search(
        [("name", "=", "Execute backup(s)"), ("model_id", "=", model_db_backup.id)]
    )
    if not act_server_id:
        act_server_id = env["ir.actions.server"].create(
            [
                {
                    "name": "Execute backup(s)",
                    "model_id": model_db_backup.id,
                    "binding_model_id": model_db_backup.id,
                    "state": "code",
                    "code": "records.action_backup()",
                    "comment": 'Execute backup from "More" menu',
                }
            ]
        )

        # Add record id name
        env["ir.model.data"].create(
            [
                {
                    "name": "action_server_backup",
                    "model": "ir.actions.server",
                    "module": MODULE_NAME,
                    "res_id": act_server_id.id,
                    "noupdate": True,
                }
            ]
        )
    else:
        act_server_id.comment = 'Execute backup from "More" menu'

    # Add constraint
    if True:
        lst_value = [
            {
                "name": "db_backup_name_unique",
                "definition": "UNIQUE(name)",
                "message": "Cannot duplicate a configuration.",
                "type": "u",
                "code_generator_id": code_generator_id.id,
                "module": code_generator_id.id,
                "model": model_db_backup.id,
            },
            {
                "name": "db_backup_days_to_keep_positive",
                "definition": "CHECK(days_to_keep >= 0)",
                "message": "I cannot remove backups from the future. Ask Doc for that.",
                "type": "u",
                "code_generator_id": code_generator_id.id,
                "module": code_generator_id.id,
                "model": model_db_backup.id,
            },
        ]
        env["ir.model.constraint"].create(lst_value)

    # Generate view
    lst_view_id = []
    # form view
    if True:
        lst_item_view = []
        # HEADER
        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "header",
                    "item_type": "button",
                    "name": "action_backup",
                    "class_attr": "oe_highlight",
                    "action_name": "action_backup",
                    "button_type": "oe_highlight",
                    "label": "Execute backup",
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        # TITLE
        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "title",
                    "item_type": "field",
                    "action_name": "name",
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        # BODY
        view_item_body_group_p1 = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "group",
                    "label": "Basic backup configuration",
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item_body_group_p1.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "folder",
                    "action_name": "folder",
                    "parent_id": view_item_body_group_p1.id,
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "days_to_keep",
                    "action_name": "days_to_keep",
                    "parent_id": view_item_body_group_p1.id,
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "method",
                    "action_name": "method",
                    "parent_id": view_item_body_group_p1.id,
                    "sequence": 3,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "backup_format",
                    "action_name": "backup_format",
                    "parent_id": view_item_body_group_p1.id,
                    "sequence": 4,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item_body_div_p1 = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "div",
                    "invisible": "method != 'sftp'",
                    "sequence": 3,
                }
            ]
        )
        lst_item_view.append(view_item_body_div_p1.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "html",
                    "class_attr": "bg-warning",
                    "background_type": "bg-warning",
                    "label": "Use SFTP with caution! This writes files to external servers under the path you specify.",
                    "parent_id": view_item_body_div_p1.id,
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item_body_group_p2 = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "group",
                    "label": "SFTP Settings",
                    "parent_id": view_item_body_div_p1.id,
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item_body_group_p2.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_host",
                    "action_name": "sftp_host",
                    "placeholder": "sftp.example.com",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_port",
                    "action_name": "sftp_port",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_user",
                    "action_name": "sftp_user",
                    "placeholder": "john",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 3,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_password",
                    "action_name": "sftp_password",
                    "password": True,
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 4,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_private_key",
                    "action_name": "sftp_private_key",
                    "placeholder": "/home/odoo/.ssh/id_rsa",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 5,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_public_host_key",
                    "action_name": "sftp_public_host_key",
                    "placeholder": "AAAA...",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 6,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_public_encryption",
                    "action_name": "sftp_public_encryption",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 7,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "button",
                    "name": "action_sftp_test_connection",
                    "action_name": "action_sftp_test_connection",
                    "icon": "fa-television",
                    "label": "Test SFTP Connection",
                    "parent_id": view_item_body_group_p2.id,
                    "sequence": 8,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "html",
                    "colspan": 2,
                    "label": """
                    Automatic backups of the database can be scheduled as follows:
                    <ol>
                    <li>Go to Settings / Technical / Automation / Scheduled Actions.</li>
                    <li>Search the action named 'Backup scheduler'.</li>
                    <li>Set the scheduler to active and fill in how often you want backups generated.</li>
                    </ol>
                    """,
                    "is_help": True,
                    "sequence": 5,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_code_generator = env["code.generator.view"].create(
            [
                {
                    "code_generator_id": code_generator_id.id,
                    "view_type": "form",
                    "view_name": "db.backup form",
                    "m2o_model": model_db_backup.id,
                    "view_item_ids": [(6, 0, lst_item_view)],
                    "has_body_sheet": True,
                    "id_name": "view_backup_conf_form",
                }
            ]
        )
        lst_view_id.append(view_code_generator.id)

    # search view
    if True:
        lst_item_view = []
        # BODY
        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "name",
                    "action_name": "name",
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "folder",
                    "action_name": "folder",
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "sftp_host",
                    "action_name": "sftp_host",
                    "sequence": 3,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_code_generator = env["code.generator.view"].create(
            [
                {
                    "code_generator_id": code_generator_id.id,
                    "view_type": "search",
                    "view_name": "db.backup search",
                    "m2o_model": model_db_backup.id,
                    "view_item_ids": [(6, 0, lst_item_view)],
                    "id_name": "view_backup_conf_search",
                }
            ]
        )
        lst_view_id.append(view_code_generator.id)

    # list view
    if True:
        lst_item_view = []
        # BODY
        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "name",
                    "action_name": "name",
                    "sequence": 1,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "folder",
                    "action_name": "folder",
                    "sequence": 2,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_item = env["code.generator.view.item"].create(
            [
                {
                    "section_type": "body",
                    "item_type": "field",
                    "name": "days_to_keep",
                    "action_name": "days_to_keep",
                    "sequence": 3,
                }
            ]
        )
        lst_item_view.append(view_item.id)

        view_code_generator = env["code.generator.view"].create(
            [
                {
                    "code_generator_id": code_generator_id.id,
                    "view_type": "list",
                    "view_name": "db.backup list",
                    "m2o_model": model_db_backup.id,
                    "view_item_ids": [(6, 0, lst_item_view)],
                    "id_name": "view_backup_conf_list",
                }
            ]
        )
        lst_view_id.append(view_code_generator.id)

    # act_window view
    if True:
        action_backup_conf_form = env["code.generator.act_window"].create(
            [
                {
                    "code_generator_id": code_generator_id.id,
                    "name": "Automated Backups",
                    "id_name": "action_backup_conf_form",
                    "model_name": "db.backup",
                    "view_type": "form",
                    "view_mode": "list,form",
                }
            ]
        )

    # menu view
    if True:
        env["code.generator.menu"].create(
            [
                {
                    "code_generator_id": code_generator_id.id,
                    "name": "Automated Backups",
                    "id_name": "backup_conf_menu",
                    "sequence": 10,
                    "parent_id_name": "base.next_id_9",
                    "m2o_act_window": action_backup_conf_form.id,
                }
            ]
        )

    # Action generate view
    wizard_view = env["code.generator.generate.views.wizard"].create(
        [
            {
                "code_generator_id": code_generator_id.id,
                "enable_generate_all": False,
                "disable_generate_access": True,
                "code_generator_view_ids": [(6, 0, lst_view_id)],
            }
        ]
    )

    wizard_view.button_generate_views()

    # Generate access
    lang = "en_US"
    group_id = env.ref("base.group_erp_manager").with_context(lang=lang)
    access_id = env["ir.model.access"].create(
        [
            {
                "name": "Read db.backup",
                "model_id": model_db_backup.id,
                "group_id": group_id.id,
                "perm_read": True,
                "perm_create": False,
                "perm_write": False,
                "perm_unlink": False,
            }
        ]
    )

    env["ir.model.data"].create(
        [
            {
                "name": "access_db_backup_read",
                "model": "ir.model.access",
                "module": MODULE_NAME,
                "res_id": access_id.id,
            }
        ]
    )

    group_id = env.ref("base.group_system").with_context(lang=lang)
    access_id = env["ir.model.access"].create(
        [
            {
                "name": "Write db.backup",
                "model_id": model_db_backup.id,
                "group_id": group_id.id,
                "perm_read": True,
                "perm_create": True,
                "perm_write": True,
                "perm_unlink": True,
            }
        ]
    )

    env["ir.model.data"].create(
        [
            {
                "name": "access_db_backup_write",
                "model": "ir.model.access",
                "module": MODULE_NAME,
                "res_id": access_id.id,
            }
        ]
    )

    # Generate module
    value = {"code_generator_ids": code_generator_id.ids}
    env["code.generator.writer"].create([value])


def uninstall_hook(env):
    code_generator_id = env["code.generator.module"].search(
        [("name", "=", MODULE_NAME)]
    )
    if code_generator_id:
        code_generator_id.unlink()
