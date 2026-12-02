#!/usr/bin/env python3
"""Keygen-Mail: process POP3 requests by subject trigger and reply via SMTP."""
import configparser
import csv
import email
import email.policy
import email.utils
import html
import logging
import poplib
import smtplib
import ssl
import subprocess
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

VERSION = '1.0.6'
CONFIG = '/etc/keygen-mail/config.ini'
TRIGGERS = '/etc/keygen-mail/triggers.txt'
DEFAULT_FILE = '/etc/keygen-mail/kommandos.txt'
ALLOWED_SENDERS = '/etc/keygen-mail/allowed_senders.txt'
MAX_MESSAGES_PER_RUN = 20

# Local parts that belong to bounce or system addresses; never answer them.
SYSTEM_LOCAL_PARTS = {
    'mailer-daemon', 'postmaster', 'noreply', 'no-reply', 'donotreply',
    'do-not-reply', 'bounce', 'bounces',
}

log = logging.getLogger('keygen-mail')


def load_triggers():
    items = []
    with open(TRIGGERS, encoding='utf-8') as handle:
        for row in csv.reader(handle, delimiter=';'):
            if not row or row[0].strip().startswith('#') or len(row) < 4:
                continue
            trigger, mode, param_b, target = [x.strip() for x in row[:4]]
            if trigger:
                items.append((trigger.lower(), mode.lower(), param_b, target))
    return sorted(items, key=lambda x: len(x[0]), reverse=True)


def load_allowed_senders():
    """Return a set of allowed addresses/@domains, or None if everyone is allowed."""
    path = Path(ALLOWED_SENDERS)
    if not path.exists():
        return None
    entries = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip().lower()
        if line and not line.startswith('#'):
            entries.add(line)
    return entries or None


def sender_allowed(address, allowed):
    if allowed is None:
        return True
    address = address.lower()
    return address in allowed or '@' + address.rsplit('@', 1)[-1] in allowed


def automatic_reason(msg, sender, own_address):
    """Return why a message must not be answered (loop protection), else None."""
    auto = str(msg.get('Auto-Submitted', '')).strip().lower()
    if auto and auto != 'no':
        return 'Auto-Submitted: ' + auto
    if str(msg.get('Precedence', '')).strip().lower() in ('bulk', 'junk', 'list', 'auto_reply'):
        return 'Precedence header'
    for header in ('X-Autoreply', 'X-Autorespond', 'List-Id', 'List-Unsubscribe'):
        if msg.get(header):
            return header + ' header'
    if str(msg.get('Return-Path', '')).strip() == '<>':
        return 'empty Return-Path (bounce)'
    if sender.split('@', 1)[0].lower() in SYSTEM_LOCAL_PARTS:
        return 'system sender address'
    if own_address and sender.lower() == own_address.lower():
        return 'own address'
    return None


def access_hint(path, action, target):
    """Explain a permission error: the service user cannot reach the file."""
    hint = f'Permission denied: cannot {action} {path} as service user keygen-mail.'
    if path.startswith('/home/') or path.startswith('/root/'):
        hint += ' Home directories are not accessible to the service;'
    return hint + f' copy the file to {target} and update the path.'


def resolve_action(subject, triggers, umskt):
    for trigger, mode, param_b, target in triggers:
        if trigger not in subject.lower():
            continue
        if mode == 'umskt':
            return ('cmd', [umskt, '-b', param_b, '-c', target])
        if mode == 'file':
            return ('file', target)
    return ('file', DEFAULT_FILE)


def one_line(value):
    return ' '.join(str(value).split())


def build_reply(cfg, msg, recipient, subject, content):
    reply = EmailMessage()
    reply['Subject'] = f'Antwort ({subject})'
    reply['From'] = email.utils.formataddr(
        (cfg['general']['sender_name'], cfg['smtp']['username']))
    reply['To'] = recipient
    reply['Date'] = email.utils.format_datetime(datetime.now().astimezone())
    reply['Message-ID'] = email.utils.make_msgid()
    original_id = one_line(msg.get('Message-ID', ''))
    if original_id:
        reply['In-Reply-To'] = original_id
        references = one_line(msg.get('References', ''))
        reply['References'] = (references + ' ' + original_id).strip()
    # RFC 3834: mark this as an automatic reply so that other systems do not answer it.
    reply['Auto-Submitted'] = 'auto-replied'
    reply['X-Auto-Response-Suppress'] = 'All'
    reply['X-Mailer'] = 'Keygen-Mail/' + VERSION
    reply.set_content(content)
    reply.add_alternative('<pre>' + html.escape(content) + '</pre>', subtype='html')
    return reply


def handle_message(cfg, msg, triggers, allowed):
    """Return a reply message, or None if the message is to be deleted unanswered.

    Raises an exception if the message should be kept for a later run.
    """
    recipient = email.utils.parseaddr(str(msg.get('From', '')))[1]
    if not recipient or '@' not in recipient:
        log.warning('Ignoring message without valid sender address')
        return None
    reason = automatic_reason(msg, recipient, cfg['smtp']['username'])
    if reason:
        log.info('Ignoring automatic message from %s (%s)', recipient, reason)
        return None
    if not sender_allowed(recipient, allowed):
        log.info('Ignoring message from %s (not in allowed_senders.txt)', recipient)
        return None
    subject = one_line(msg.get('Subject', ''))
    mode, value = resolve_action(subject, triggers, cfg['umskt']['path'])
    if mode == 'cmd':
        try:
            res = subprocess.run(value, capture_output=True, text=True, errors='replace', timeout=120)
        except FileNotFoundError:
            raise RuntimeError(f'UMSKT not found: {value[0]} (check [umskt] path in {CONFIG})') from None
        except PermissionError:
            raise RuntimeError(access_hint(value[0], 'run', '/usr/local/bin/umskt')) from None
        content = res.stdout + '\n' + res.stderr
        if res.returncode:
            raise RuntimeError('UMSKT failed: ' + content.strip())
    else:
        try:
            content = Path(value).read_text(encoding='utf-8')
        except FileNotFoundError:
            raise RuntimeError(f'Reply file not found: {value} (check {TRIGGERS})') from None
        except PermissionError:
            raise RuntimeError(access_hint(value, 'read', '/etc/keygen-mail/')) from None
    log.info('Replying to %s', recipient)
    return build_reply(cfg, msg, recipient, subject, content)


def connect_smtp(cfg, context):
    smtp = smtplib.SMTP(cfg['smtp']['server'], cfg.getint('smtp', 'port'), timeout=30)
    try:
        if cfg.getboolean('smtp', 'starttls', fallback=True):
            smtp.starttls(context=context)
        smtp.login(cfg['smtp']['username'], cfg['smtp']['password'])
    except Exception:
        smtp.close()
        raise
    return smtp


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    cfg = configparser.ConfigParser(interpolation=None)
    if not cfg.read(CONFIG, encoding='utf-8'):
        raise RuntimeError('Missing config: ' + CONFIG)
    triggers = load_triggers()
    allowed = load_allowed_senders()
    # Verify server certificates; Python's poplib/smtplib defaults do not.
    context = ssl.create_default_context()
    pop = poplib.POP3_SSL(cfg['pop3']['server'], cfg.getint('pop3', 'port'),
                          timeout=30, context=context)
    smtp = None
    failed = False
    try:
        pop.user(cfg['pop3']['username'])
        pop.pass_(cfg['pop3']['password'])
        count = len(pop.list()[1])
        if count > MAX_MESSAGES_PER_RUN:
            log.info('%d messages waiting; processing %d in this run', count, MAX_MESSAGES_PER_RUN)
        # Oldest message first.
        for number in range(1, min(count, MAX_MESSAGES_PER_RUN) + 1):
            _, lines, _ = pop.retr(number)
            msg = email.message_from_bytes(b'\r\n'.join(lines), policy=email.policy.default)
            try:
                reply = handle_message(cfg, msg, triggers, allowed)
            except Exception as exc:  # keep the message, continue with the next one
                log.error('Message %d kept for a later run: %s', number, exc)
                failed = True
                continue
            if reply is not None:
                try:
                    if smtp is None:
                        smtp = connect_smtp(cfg, context)
                    smtp.send_message(reply)
                except smtplib.SMTPRecipientsRefused:
                    log.warning('Recipient refused by SMTP server; message %d deleted', number)
                except (smtplib.SMTPException, OSError) as exc:
                    log.error('SMTP delivery failed, stopping this run: %s', exc)
                    failed = True
                    break
            # Delete only after successful delivery (or deliberate ignore).
            pop.dele(number)
    finally:
        if smtp is not None:
            try:
                smtp.quit()
            except (smtplib.SMTPException, OSError):
                smtp.close()
        # QUIT commits the deletions of all messages handled so far.
        try:
            pop.quit()
        except (OSError, poplib.error_proto):
            pop.close()
    return 1 if failed else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        log.exception('Keygen-Mail failed')
        sys.exit(1)
