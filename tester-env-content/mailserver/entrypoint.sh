#!/bin/sh
set -eu

for user in alice bob; do
  mkdir -p "/var/mail/vhosts/example.com/${user}/Maildir/cur" \
           "/var/mail/vhosts/example.com/${user}/Maildir/new" \
           "/var/mail/vhosts/example.com/${user}/Maildir/tmp" \
           "/var/mail/vhosts/example.com/${user}/sieve"
done
chown -R maildata:maildata /var/mail/vhosts

mkdir -p /var/spool/postfix/private /run/dovecot
postfix set-permissions >/dev/null 2>&1 || true
newaliases >/dev/null 2>&1 || true

exec /usr/bin/supervisord -c /etc/supervisor.conf
